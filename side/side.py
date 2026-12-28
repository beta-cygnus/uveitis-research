"""Within-mouse directional agreement in public animal data. Offline, standard library."""
import argparse
import csv
import hashlib
import io
import xml.etree.ElementTree as ET
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
from zipfile import ZipFile
from margins import references


HERE = Path(__file__).resolve().parent
ARCHIVE = "4b68df606db6ea8f41fd6038cc9726d1126c2bd90bad4bb467d5d8f80fa66495"
BOOK = "12d4d7b760e87c0dc3c354241a5bf6739570c75bcfd0a354d82132eda6503bd1"
PANELS = {"2A": (2, 3, 56), "2B": (2, 60, 80), "3A": (3, 3, 24),
          "4-1": (4, 3, 23), "4-2": (4, 24, 64), "4-3": (4, 65, 94)}
FIELDS = "panel row block day21_R day21_L day27_R day27_L hist28_R hist28_L".split()
SPLITS = {"2A": 28, "2B": 8, "3A": 13, "4-1": 13, "4-2": 22, "4-3": 20}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def table(records):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return out.getvalue()


def extract(path):
    """Verify the published supplement before reading six score columns only."""
    raw = path.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == ARCHIVE, "Unexpected source ZIP")
    with ZipFile(io.BytesIO(raw)) as source:
        book = source.read("cells-916613-supplementary_dataset.xlsx")
    check(hashlib.sha256(book).hexdigest() == BOOK, "Unexpected workbook")
    result = []
    with ZipFile(io.BytesIO(book)) as b:
        sheets = ET.fromstring(b.read("xl/workbook.xml")).findall(".//{*}sheet")
        strings = ["".join(t.itertext()) for t in ET.fromstring(b.read("xl/sharedStrings.xml"))]
        for panel, (fig, first, last) in PANELS.items():
            check(sheets[fig - 2].get("name") == f"DATA-Fig{fig}", "Wrong tab")
            sheet = ET.fromstring(b.read(f"xl/worksheets/sheet{fig-1}.xml"))
            cells = {}
            for cell in sheet.findall(".//{*}c"):
                v = cell.findtext("{*}v")
                if v is not None:
                    cells[cell.get("r")] = strings[int(v)] if cell.get("t") == "s" else v
            columns = "CDEFGH" if fig == 4 else "BCDEFG"
            head = 58 if panel == "2B" else 1
            check([cells[col + str(head)] for col in columns[::2]] ==
                  ["21. day", "27. day", "Histology"], "Wrong endpoints")
            check([cells[col + str(head + 1)] for col in columns] == ["R", "L"] * 3, "Side header")
            groups = [cells["A" + str(index)] for index in range(first, last+1)]
            stop = SPLITS[panel]
            check(groups[0] != groups[-1] and groups == [groups[0]] * stop +
                  [groups[-1]] * (len(groups)-stop), "Unexpected group boundaries")
            for number, index in enumerate(range(first, last + 1), 1):
                raw = [cells[col + str(index)] for col in columns]
                check(set(raw) <= set("01234") | {"N", "N/A", "-"}, "Invalid grade")
                grades = [v if v.isdigit() else "" for v in raw]
                result.append(dict(zip(FIELDS, [panel, number, "a" if number <= stop else "b"] + grades)))
    return table(result)


def parse(text):
    data = csv.DictReader(io.StringIO(text))
    check(data.fieldnames == FIELDS, "Unexpected columns")
    expected = [(key, str(n)) for key, (_, a, b) in PANELS.items() for n in range(1, b - a + 2)]
    rows = list(data)
    check([(r["panel"], r["row"]) for r in rows] == expected, "Unexpected inventory")
    result = {p: [] for p in PANELS}
    for row in rows:
        check(row["block"] == ("a" if int(row["row"]) <= SPLITS[row["panel"]] else "b"),
              "Unexpected masked group")
        check(None not in row and all(row[k] in set("01234") | {""} for k in FIELDS[3:]),
              "Unexpected grade")
        result[row["panel"]].append(tuple(int(row[k]) if row[k] else None for k in FIELDS[3:]))
    return result


def direction(right, left, gap):
    if right >= left + gap:
        return "R"
    if left >= right + gap:
        return "L"
    return "="


def bounds(rows):
    """Attainable (C,D) states after all joint completions on each mouse row."""
    states = {(0, 0)}
    for row in rows:
        values = [range(5) if x is None else (x,) for x in row]
        choices = set()
        for a, b, x, y in product(*values):
            sign = (a - b) * (x - y)
            choices.add((int(sign > 0), int(sign < 0)))
        states = {(c + i, d + j) for c, d in states for i, j in choices}
    diff = [c - d for c, d in states]
    shares = [Fraction(c, c + d) for c, d in states if c + d]
    return dict(net_min=min(diff), net_max=max(diff),
                share_min=min(shares, default=""), share_max=max(shares, default=""),
                possibly_undefined=int((0, 0) in states))


def summary(panel, label, rows, gap=1):
    counts, same, opposite = Counter(), [], []
    for i, grades in rows:
        if None in grades:
            counts["missing"] += 1
            continue
        a, b, x, y = grades
        order = direction(a, b, gap) + direction(x, y, gap)
        if "=" in order:
            counts["both_tie" if order == "==" else
                   "clinical_tie" if order[0] == "=" else "histology_tie"] += 1
        else:
            counts[order] += 1
            (same if order[0] == order[1] else opposite).append(str(i))
    c, d = len(same), len(opposite)
    complete = len(rows) - counts["missing"]
    r, l, u, v = (counts[k] for k in ("RR", "LL", "RL", "LR"))
    num = (r + u) * (r + v) + (l + u) * (l + v)
    return dict(panel=panel, comparison=label, total=len(rows), complete=complete,
                missing=counts["missing"], clinical_only_tie=counts["clinical_tie"],
                histology_only_tie=counts["histology_tie"], both_tie=counts["both_tie"],
                RR=r, LL=l, RL=u, LR=v, C=c, D=d, net=c-d,
                net_per_complete=Fraction(c-d, complete) if complete else "",
                same_fraction=Fraction(c, c+d) if c+d else "",
                expected_C=Fraction(num, c+d) if c+d else "",
                swaps_to_nonpositive=max(0, (c-d+1)//2),
                C_rows=" ".join(same), D_rows=" ".join(opposite))


def calculate(text):
    summaries, uncertainty, references_table = [], [], []
    for panel, rows in parse(text).items():
        primary = [(i, r[2:]) for i, r in enumerate(rows, 1)]
        blocks = [i < SPLITS[panel] for i in range(len(rows))]
        references_table.extend(references(panel, "D27", primary, blocks))
        summaries.append(summary(panel, "D27", primary))
        summaries.append(summary(panel, "D27_gap2", primary, 2))
        for day, offset in ((21, 0), (27, 2)):
            common = [(i, r[offset:offset+2] + r[-2:]) for i, r in enumerate(rows, 1) if None not in r]
            summaries.append(summary(panel, f"D{day}_common", common))
            references_table.extend(references(panel, f"D{day}_common", common, blocks))
        uncertainty.append(dict(panel=panel, total=len(rows), **bounds([r for _, r in primary])))
    return {"results.csv": table(summaries), "bounds.csv": table(uncertainty),
            "margins.csv": table(references_table)}


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--source", type=Path, help="official ZIP already held locally")
    cli.add_argument("--write", action="store_true", help="regenerate derived CSVs")
    args = cli.parse_args()
    pairs = HERE / "pairs.csv"
    text = extract(args.source) if args.source else pairs.read_text(encoding="ascii")
    outputs = {"pairs.csv": text, **calculate(text)}
    for name, derived in outputs.items():
        path = HERE / name
        if args.write:
            path.write_text(derived, encoding="ascii", newline="")
        else:
            check(path.read_text(encoding="ascii") == derived, "Mismatch in " + name)
    print("Verified six separate panels" + (" against the public workbook" if args.source else ""))


if __name__ == "__main__":
    main()
