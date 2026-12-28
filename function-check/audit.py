"""Offline audit of three public animal measurement datasets. Python 3.10+.

The default verifies arithmetic on aggregates. Optional source checks use
only the exact published files, reading bytes after validating each digest.
No network access, file writes, estimates of linkage or animal-level output.
"""
import argparse
import csv
import hashlib
import io
from collections import Counter
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
FIELDS = ["sex_code", "genotype_code", "erg_n", "oct_n", "agree",
          "sex_only", "genotype_only", "both"]
HASH = {
    "ERG": "c0493ce3c7b4ca65bf8fc931c67dae11d69d2985d7e68d58936acfaaa18faab5",
    "OCT": "9f3bd6cc9525a1cfa6c41dc52becb922ea28e432850efd62658ce077e098d0e4",
    "S2": "3068cee9b898e30ac7332baaf46990d3bd67ea87c53c0a69cd28a3ab341e5757",
    "S3": "1109140e3e3c07d183bc998d9f1911052ddbd8064c779143f1bc320a61ac88b4",
    "PDF": "e475f460f70f750a70cb5b9fa8ed2008c8b8c6644f2335e08fe162bba0be9fc9",
}
LEVELS = list(product((1, 2), repeat=2))


def require(test, message):
    if not test:
        raise ValueError(message)


def aggregates():
    with (HERE/"conflicts.csv").open(encoding="utf-8-sig", newline="") as stream:
        rd = csv.reader(stream)
        require(next(rd) == FIELDS, "unexpected table header")
        rows = [tuple(map(int, r)) for r in rd]
    require([r[:2] for r in rows] == LEVELS, "unexpected strata")
    # The four conflict columns describe the overlap by ERG stratum.
    seen_oct = Counter()
    for sx, gt, e, o, same, sex, geno, both in rows:
        require(min(o, same, sex, geno, both) >= 0, "negative count")
        require(e == same+sex+geno+both, "ERG count mismatch")
        seen_oct[sx, gt] += same
        seen_oct[3-sx, gt] += sex
        seen_oct[sx, 3-gt] += geno
        seen_oct[3-sx, 3-gt] += both
    require(all(seen_oct[s, g] <= o for s, g, _, o, *_ in rows), "exceeds OCT margin")
    sums = tuple(map(sum, zip(*rows)))
    require(sums[2:] == (61, 84, 37, 4, 12, 8), "unexpected totals")
    e, o, same, sex, geno, both = sums[2:]
    print(f"NF1 aggregate arithmetic: ERG {e}, OCT {o}, conflicts {e-same}/{e}"
          f" (sex {sex+both}, genotype {geno+both}, both {both}), unresolved {same}")
    return rows


def checked(path, source):
    require(path.stat().st_size < 500_000, "unexpected source size")
    body = path.read_bytes()
    require(hashlib.sha256(body).hexdigest() == HASH[source], "unrecognized "+source)
    return body


def read_sheet(path, source, number=1):
    """Small reader only for the four fingerprinted XLSX files."""
    with ZipFile(io.BytesIO(checked(path, source))) as z:
        strings = ["".join(t.text or "" for t in s.findall(".//{*}t"))
                   for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(z.read(f"xl/worksheets/sheet{number}.xml"))
        previous = 0
        for row in sheet.findall(".//{*}sheetData/{*}row"):
            # XLSX may omit an entirely empty line, as in Table S2 row 4.
            for _ in range(previous + 1, int(row.get("r"))):
                yield {}
            previous = int(row.get("r"))
            fields = {}
            for cell in row.findall("{*}c"):
                v = cell.findtext("{*}v", "")
                if v:
                    key = cell.attrib["r"].rstrip("0123456789")
                    fields[key] = strings[int(v)] if cell.get("t") == "s" else v
            yield fields


def metadata(path, source):
    rows = read_sheet(path, source)
    names = next(rows)
    require([names[k] for k in "ABC"] == ["ID_num", "Sex", "Genotype"], "unexpected key")
    if source == "ERG":
        cols = [v for k, v in names.items() if k not in ("A", "B", "C")]
        require(len(cols) == 90 and all(v.endswith("_R") for v in cols), "ERG schema")
    else:
        require({"Total_R", "Total_L", "Total_M"} <= set(names.values()), "OCT schema")
    out = {}
    for r in rows:
        if not r:
            continue
        key = int(r["A"])
        pair = int(r["B"]), int(r["C"])
        require(key not in out and pair in LEVELS, "unexpected metadata")
        out[key] = pair
    return out


def check_nf(erg, oct_file, expected):
    a = metadata(erg, "ERG")
    b = metadata(oct_file, "OCT")
    require(a.keys() <= b.keys(), "unmatched ERG numbers")
    actual = []
    for code in LEVELS:
        found = Counter((a[k][0] != b[k][0], a[k][1] != b[k][1]) for k in a if a[k] == code)
        actual.append((*code, sum(found.values()), sum(v == code for v in b.values()),
                       found[False, False], found[True, False],
                       found[False, True], found[True, True]))
    require(actual == expected, "source conflict table differs")
    print("NF1 workbooks verified. Number overlap does not establish identity.")


def check_mitf(oct_file, erg):
    oct_rows = list(read_sheet(oct_file, "S2", 7))
    erg_rows = list(read_sheet(erg, "S3"))
    require(oct_rows[4]["C"] == "OCT source ID", "unexpected S2 column")
    require("column order" in oct_rows[2]["A"], "missing OCT warning")
    require("cohort-position" in erg_rows[2]["A"], "missing ERG warning")
    oct_data, data = oct_rows[5:], erg_rows[5:]
    require(len(oct_data) == len({r["C"] for r in oct_data}) == 28, "OCT counts")
    require(Counter(r["A"] for r in oct_data) == {"3": 14, "12": 14}, "OCT ages")
    require(Counter(r["D"] for r in data) == {"3": 504, "12": 504}, "ERG ages")
    require(all("K" not in r and r["L"] == "Unverified across assays" for r in data),
            "check original-acquisition IDs and linkage status")
    labels = [{r["F"] for r in data if r["D"] == age} for age in ("3", "12")]
    require(len(labels[0]) == len(labels[1]) == 12 and labels[0].isdisjoint(labels[1]),
            "unexpected placeholder overlap")
    print("Mitf verified: 28 OCT labels, 1,008 measurement rows without acquisition IDs.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--nf1", nargs=2, type=Path, metavar=("ERG", "OCT"))
    p.add_argument("--mitf", nargs=2, type=Path, metavar=("S2", "S3"))
    p.add_argument("--myopia", type=Path, metavar="SUPPLEMENTARY_TABLES_PDF")
    args = p.parse_args()
    expected = aggregates()
    if args.nf1:
        check_nf(*args.nf1, expected)
    if args.mitf:
        check_mitf(*args.mitf)
    if args.myopia:
        checked(args.myopia, "PDF")
        print("Myopia summary PDF fingerprint verified. Content assessment was manual.")


if __name__ == "__main__":
    main()
