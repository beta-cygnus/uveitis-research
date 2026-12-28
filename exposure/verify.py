"""Aggregate checks. No images or record keys in outputs."""
import argparse
import csv
import hashlib
from pathlib import Path
from xml.etree import ElementTree as XML
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
# Separate same-day BRVO example, Supplementary Table 1, doi:10.6084/m9.figshare.21694847.
# Rows multicolor, columns standard color. Order absent, slight, clear.
SAME_DAY = ((10, 0, 0), (2, 8, 0), (0, 5, 1))
DOCX_SHA = "02851787da811ca65cc1a8a42da9175e401e3da376ce740b902088a1ae131d4d"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def table(name):
    with (HERE / name).open(encoding="utf8", newline="") as f:
        return list(csv.reader(f))


def summary():
    rows, labels = table("overlap.csv"), table("labels.csv")
    check(len(rows) == 9 and len(labels) == 4, "Missing summaries")
    for kind, mode, *values in rows[1:]:
        total, add, dual, images, hint, moved, far, strict, si, sh, sm, peak = map(int, values)
        check(0 <= strict <= dual <= add <= total and strict <= far <= add, "Mask totals")
        check(0 <= sh <= hint <= dual and sh <= strict and 0 <= sm <= moved <= add, "Control totals")
        check(0 <= si <= images <= 16 and si <= strict and peak <= dual <= images * peak, "Image totals")
    n = {(x, y): list(map(int, counts)) for x, y, *counts in rows[1:]}
    q = {label: list(map(int, v)) for label, *v in labels[1:]}
    ma = n["Microaneurysms", "added"]
    check(sum(r[0] for r in q.values()) == ma[0] == 390 and
          q["none"][0] == ma[1] == 134 and q["none"][3] == ma[2] == 5, "Microaneurysm accounting")
    check(q["other_only"][:2] == [163, 161] and sum(q[k][3] for k in ("none", "other_only")) == 70,
          "Cross-label counts")
    check(ma[3:5] == [3, 5] and ma[7:9] == [3, 2] and q["none"][4] == 5, "Repeated location claims")
    return rows, labels


def verify_docx(path):
    check(hashlib.sha256(path.read_bytes()).hexdigest() == DOCX_SHA, "Changed BRVO source")
    with ZipFile(path) as doc:
        xml = XML.fromstring(doc.read("word/document.xml"))
    rows = [["".join(c.itertext()) for c in r.findall("{*}tc")]
            for r in xml.findall(".//{*}tbl/{*}tr")]
    check(len(rows) == 6 and tuple(tuple(map(int, r[2:5])) for r in rows[2:5]) == SAME_DAY,
          "BRVO table mismatch")


def same_day():
    check(list(map(sum, SAME_DAY)) == [10, 10, 6] and
          list(map(sum, zip(*SAME_DAY))) == [12, 13, 1], "Same-day margins")
    cases = [(i, j) for i, r in enumerate(SAME_DAY) for j, x in enumerate(r) for _ in range(x)]
    check(len(cases) == 26 and sum(i > j for i, j in cases) == 7 and
          sum(j == 0 < i for i, j in cases) == 2 and not any(j > i for i, j in cases),
          "Same-day transitions")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--zip", type=Path, help="Original LesionVariabilityStudy.zip")
    ap.add_argument("--docx", type=Path, help="Original BRVO Supplementary Table 1")
    args = ap.parse_args()
    archive_counts = summary()
    same_day()
    print("PASS aggregate identities on 16 repeated images and separate 26-eye table")
    if args.zip:
        import masks
        main, labels, distances = masks.derive(args.zip)
        check((main, labels) == archive_counts, "Source masks differ")
        check(distances == [39, 163, 236], "Distance check")
        print("PASS four classes and three strict locations, pinned original ZIP")
    if args.docx:
        verify_docx(args.docx)
        print("PASS separate same-day table, pinned original DOCX")
