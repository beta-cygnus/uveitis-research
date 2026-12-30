"""Audit Ren Figure 2D in the original publisher workbook. Prints aggregates only."""
from collections import Counter
from pathlib import Path
import argparse

from check import need, read


def examine(book):
    from openpyxl import load_workbook
    item, = [r for r in read("receipts") if r["kind"] == "supplement" and r["id"] == "PMC13134722"]
    from hashlib import sha256
    need(sha256(book.read_bytes()).hexdigest() == item["sha256"], "Unexpected workbook version")
    wb = load_workbook(book, data_only=True)
    s = wb["Figure 2D"]
    need((s.max_row, s.max_column) == (19, 10) and s["G1"].value == "Inflammation at Month 1", "month")
    need([s.cell(2, j).value for j in range(7, 11)] == ["ACC", "ACF", "VH", "VC"], "column names")
    ids, both, records = set(), 0, []
    for i in range(3, 19, 2):
        animal = s.cell(i, 1).value
        need(animal and animal not in ids and f"A{i}:A{i+1}" in s.merged_cells, "animal key")
        ids.add(animal)
        need({s.cell(j, 2).value for j in (i, i+1)} == {"LE", "RE"}, "side")
        pair = [tuple(s.cell(j, k).value for k in (7, 8, 9, 10)) for j in (i, i+1)]
        both += pair[0][0] != pair[1][0]
        records.extend(pair)
    need(len(ids) == 8 and len(records) == 16 and both == 3, "pairs")
    need(Counter((r[2], r[3]) for r in records) == {(0, 1): 16}, "VH and VC")
    print("PASS 16 eyes with grade 1 vitreous cells and 0 haze. Anterior cell grades differ in", both, "of 8 animals.")
    wb.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("book", type=Path)
    examine(parser.parse_args().book)
