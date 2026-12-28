"""Verify paired-eye controls from the exact Liber et al. deposit, doi:10.12751/g-node.91g71z."""
import hashlib
import io
import math
import re
import zipfile
from xml.etree import ElementTree as XML

SHA = "19d9178228eb02629e14d088b234610ab08669ab3e3247d5171ed7e082fb4f58"
# Count, first data rows, mouse ID plus amplitude columns on the two sheets.
LAYOUT = {
    "DMDnull_ERG flash data.xlsx": (12, 37, 7, "PQRSTU", "GH"),
    "Mdx2cv_ERG flash data.xlsx": (16, 46, 6, "PQRSTU", "HI"),
    "Mdx5cv_ERG Flash data.xlsx": (16, 46, 7, "PQRSTU", "HI"),
    "Mdx_ERG Flash data.xlsx": (16, 46, 6, "PQRSTU", "HJ"),
    "Mdx52 ERG Flash data.xlsx": (6, 27, 7, "OPQRST", "GH"),
}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def read_sheet(book, dark):
    shared = ["".join(x.itertext()) for x in XML.fromstring(book.read("xl/sharedStrings.xml"))]
    styles = XML.fromstring(book.read("xl/styles.xml"))
    fills = styles.find("{*}fills")
    xfs = styles.find("{*}cellXfs")
    table, themes = {}, {}
    page = XML.fromstring(book.read(f"xl/worksheets/sheet{1 if dark else 3}.xml"))
    for c in page.findall(".//{*}c"):
        v = c.findtext("{*}v")
        if v is None:
            continue
        key = c.get("r")
        table[key] = shared[int(v)] if c.get("t") == "s" else v
        xf = xfs[int(c.get("s", 0))]
        fg = fills[int(xf.get("fillId", 0))].find(".//{*}fgColor")
        if fg is not None:
            themes[key] = fg.get("theme")
    return table, themes


def eyes(book, panel, n, dark, first, cols):
    table, themes = read_sheet(book, dark)
    require(any("amp" in val.lower() and "b-wave" in val.lower() and "µV" in val
                and int(cell[1:]) < first for cell, val in table.items()
                if cell[0] in cols and cell[1:].isdigit()), "Wrong amplitude block")
    header = [table[c + str(first - 1)] for c in cols[1:]]
    require(header[-1].startswith("0.3 log") and (not dark or
            list(map(float, header[:-1])) == [-3.7, -2.7, -1.7, -0.7]), "Strength headers")
    label = chr(ord(cols[0]) - 1)
    duplicate = chr(ord(cols[0]) - (13 if dark else 5))
    anchors, found = {}, {}
    for row in range(first, first + 2 * n):
        key = cols[0] + str(row)
        other = duplicate + str(row)
        match = re.fullmatch(r"(\d+)\s*WT", table[key])
        require(match and table[key] == table[other] and themes[key] == themes[other],
                "Mismatched control label")
        marker = themes[key]
        identifier = (int(match[1]), marker)
        name = table.get(label + str(row), "").strip().lower()
        if name:
            require(name in ("right eye", "left eye") and anchors.setdefault(marker, name[0]) == name[0],
                    "Eye legend")
        require(identifier not in found, "Duplicate side")
        b = tuple(float(table[c + str(row)]) for c in cols[1:])
        require(all(0 < v < math.inf for v in b), "Missing or nonpositive amplitude")
        found[identifier] = b
    require(anchors == {"4": "r", "5": "l"}, "Eye labels or workbook theme changed")
    result = {(k, anchors[color]): b for (k, color), b in found.items()}
    require(len({k for k, _ in result}) == n and len(result) == n * 2, f"Eye pairing in {panel}")
    return result


def extract(source):
    data = source.read_bytes()
    require(hashlib.sha256(data).hexdigest() == SHA, "Wrong source ZIP")
    seen, dark_traces, light_values, rows = set(), set(), set(), []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require({f for f in z.namelist() if f.endswith(".xlsx")} == LAYOUT.keys(), "Workbook names")
        for filename, (n, drow, lrow, dcols, lcols) in LAYOUT.items():
            panel = re.split(r"[ _]", filename)[0]
            with zipfile.ZipFile(io.BytesIO(z.read(filename))) as book:
                dark = eyes(book, panel, n, True, drow, dcols)
                light = eyes(book, panel, n, False, lrow, lcols)
            require(dark.keys() == light.keys(), "Eye sets differ")
            dark_traces.update(dark.values())
            light_values.update(light.values())
            for key in sorted({k for k, _ in dark}):
                require(key not in seen, "Cross-panel ID overlap")
                seen.add(key)
                right = dark[key, "r"] + light[key, "r"]
                left = dark[key, "l"] + light[key, "l"]
                rows.append((panel, *(r / l for r, l in zip(right, left))))
    require(len(seen) == 66 and len(dark_traces) == len(light_values) == 132, "Repeat values")
    # Sort by derived ratios, omit all source numbers and raw amplitudes.
    return sorted(rows)
