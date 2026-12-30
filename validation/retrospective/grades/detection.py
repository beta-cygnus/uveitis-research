"""Verify the public aggregate counts or replay the two original files offline."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BOOK = "1d4b2498f6b8ba742e567b16dc267b558c5225b59058dfe475ea9b1214376da3"
STOP = "95329af8889901384ba63af1375e0b25995118dd0357b0a7e7aea928a8c92598"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_flags(book):
    """Use ophthalmic findings only. Do not infer an animal/person key."""
    check(hashlib.sha256(book.read_bytes()).hexdigest() == BOOK, "Workbook digest changed")
    with ZipFile(book) as z:
        shared = ET.fromstring(z.read("xl/sharedStrings.xml"))
        labels = ["".join(t.text or "" for t in s.iterfind(".//{*}t")) for s in shared]
        data = ET.fromstring(z.read("xl/worksheets/sheet1.xml")).find("{*}sheetData")
        rows = []
        for source in data:
            values = {}
            for cell in source.findall("{*}c"):
                key = cell.attrib["r"].rstrip("0123456789")
                if key not in {"E","F","G","H","I","Q","R"}:
                    continue
                text = cell.findtext("{*}v", "")
                if text:
                    values[key] = labels[int(text)] if cell.get("t") == "s" else text
            if not values:
                continue
            if source.get("r") == "1":
                check([values[k] for k in "EFGHI"] == [
                    "L:2/R1", "W-OCT:VO", "W-OCT:Cell", "Medical Record:VO", "Medical Record:Cell"
                ], "Code headings")
                continue
            check(values["E"] in {"1","2"}, "Side")
            check(all(values[k] in {"0","1"} for k in "FGHI"), "Unknown finding")
            check(values.get("R") in {None,"0","1"} and
                  (values.get("Q") == "NA") == ("R" not in values), "Missing imaging code")
            rows.append(values)
    return rows


def tabulate(rows):
    # First field refers to W-OCT, second to the clinical record.
    def counts(group, first, second):
        table = Counter((r[first], r[second]) for r in group)
        return {x+y:table[x,y] for x in "01" for y in "01"}
    subset = [r for r in rows if r["F"] == r["H"] == "0"]
    return {
        "doi":"10.1371/journal.pone.0281714.s001",
        "sha256":BOOK,
        "eyes":len(rows),
        "right":sum(r["E"] == "1" for r in rows),
        "opacity":counts(rows, "F", "H"),
        "cells":counts(rows, "G", "I"),
        "cells_if_neither_opacity":counts(subset, "G", "I"),
        "leakage_observed":sum("R" in r for r in rows),
        "leakage_positive":sum(r.get("R") == "1" for r in rows),
    }


def read_stop(path):
    check(hashlib.sha256(path.read_bytes()).hexdigest() == STOP, "XML digest changed")
    xml = ET.parse(path)
    def text(node):
        return " ".join("".join(node.itertext()).split())
    abstract = text(xml.find(".//abstract"))
    check("37 eyes (37 patients)" in abstract and "Seven eyes had ungradable images" in abstract,
          "Original denominator")
    table, = [t for t in xml.findall(".//table-wrap") if text(t.find("label")) == "Table 4"]
    entries = []
    for row in table.findall(".//tbody/tr"):
        label, *counts = (text(c) for c in row)
        num = int(re.search(r"n = (\d+)", label)[1])
        entries.append([num] + [0 if x == "0" else int(re.search(r"\((\d+)\)", x)[1])
                                for x in counts])
    return {"doi":"10.1186/s40942-020-00245-w", "sha256":STOP,
            "enrolled":37, "ungradable":7, "table4":entries}


def audit(saved):
    a, b = saved["misawa"], saved["stop"]
    check(a["sha256"] == BOOK and b["sha256"] == STOP, "Source provenance")
    def yes(table):
        return [table["10"]+table["11"], table["01"]+table["11"]]
    def disagree(table):
        return table["01"]+table["10"]
    op, cells, clear = (a[k] for k in ("opacity","cells","cells_if_neither_opacity"))
    check(sum(op.values()) == sum(cells.values()) == a["eyes"] == 132 and a["right"] == 66, "Eyes")
    check(yes(op) == [30,20] and yes(cells) == [72,42], "Misawa table 1")
    check((a["leakage_observed"], a["leakage_positive"]) == (80,50), "Angiography denominators")
    check(op["00"] == sum(clear.values()) == 88 and disagree(clear) == 37 and clear["10"] == 26,
          "Negative opacity records")
    check(disagree(cells) == 58 and disagree(op) == 38, "All disagreements")
    check(all(cells[k] >= clear[k] for k in cells), "Invalid nested table")
    pooled, arm1, arm2 = b["table4"]
    check([i+j for i,j in zip(arm1,arm2)] == pooled == [30,25,3,2], "STOP pooled")
    check(b["enrolled"] - b["ungradable"] == pooled[0] == sum(pooled[1:]), "STOP denominator")
    check([arm1[0],arm2[0]] == [15,15] and [sum(arm1[1:]), sum(arm2[1:])] == [16,14],
          "STOP arm mismatch")
    print(f"Cell calls disagree in {disagree(clear)}/{sum(clear.values())} without either opacity flag.")
    print(f"STOP: {pooled[1]}/{pooled[0]} improved among gradable pairs. "
          f"Possible total {pooled[1]} to {pooled[1]+b['ungradable']} of {b['enrolled']}. "
          "Subgroup counts not reconciled.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--book", type=Path, help="Original Misawa S1 XLSX")
    cli.add_argument("--stop", type=Path, help="Original STOP-Uveitis XML")
    args = cli.parse_args()
    saved = json.loads((HERE/"detection.json").read_text(encoding="utf-8"))
    audit(saved)
    if args.book:
        check(tabulate(read_flags(args.book)) == saved["misawa"], "Workbook replay")
        print("Misawa original workbook reproduced.")
    if args.stop:
        check(read_stop(args.stop) == saved["stop"], "STOP XML replay")
        print("STOP-Uveitis original XML reproduced.")
    if not (args.stop or args.book):
        print("Aggregate consistency only. Supply original files to check transcription.")


if __name__ == "__main__":
    main()
