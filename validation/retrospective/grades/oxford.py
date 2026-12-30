"""Cross-check Oxford source labels and a separate archival reference substitution."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import median
from xml.etree import ElementTree as ET

from ahn import check, read_original

XML = "61f14f8a2b9c50d6c731f3e6b508fdb9f17f72c57e2ff757710ef0f533c33b8f"
GRAPHICS = (
    "da439737de6b7b2a5d816c156e3f72354a696c0af1d908540ca9b911cf0d9d66",
    "7719d0cc49e46c575b7084019472fbde9c63c21b973b6e7ff3c0c795a4beed2e",
    "8f6707eb00b508e63ab3dd174bfd8596454ce8b18797e114218818ef8881128c",
)


def check_article(path):
    check(sha256(path.read_bytes()).hexdigest() == XML, "Article digest changed")
    tree = ET.parse(path)
    check(len(tree.findall(".//fig")) == 3 and not tree.findall(".//supplementary-material"),
          "Article contents changed")
    words = lambda elt: " ".join("".join(elt.itertext()).split())
    caption = words(tree.find(".//fig[@id='fig1']/caption"))
    check("4 weeks" in caption and "(C and D)" in caption, "Caption")
    rows = tree.findall(".//table-wrap[@id='tbl2']//tbody/tr")
    check(len(rows) == 6 and all(x in words(rows[4]) for x in (
        "baseline", "relative to fellow eye", "<10%", ">10%", "diffuse"
    )), "Choroidal reference")
    check("microperimetry" in words(rows[2]) and "F0" in words(rows[2]), "Functional row")
    print("Source article, caption and Table 2 verified. Panel labels require a visual read.")


def paired_summary(rows):
    def delta(r):
        _, b, c, _, e = r
        return abs(F(100*(e-b), b) - F(100*(c-b), b))
    ds = [delta(r) for r in rows]
    return len(ds), median(ds), sum(x > 10 for x in ds), sum(x == 10 for x in ds)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--book", type=Path, help="Original Ahn S1 workbook")
    cli.add_argument("--article", type=Path, help="Original Oxford XML")
    cli.add_argument("--figures", nargs=3, type=Path, help="Oxford JPEGs 1, 2, 3")
    cli.add_argument("--labels", nargs=6, type=int,
                     help="Read Fig 3 left to right, best-corrected then low-luminance in each panel")
    args = cli.parse_args()
    if args.article:
        check_article(args.article)
    if args.figures:
        check(tuple(sha256(f.read_bytes()).hexdigest() for f in args.figures) == GRAPHICS,
              "Figure files changed")
        print("Original JPEGs identified by digest. This does not check their interpretation.")
    # Consecutive changes read from Figure 3. No linkage to Figures 1 or 2.
    changes = ((-14,13), (-26,20))
    if args.labels:
        z = args.labels
        check(tuple((z[i+2]-z[i],z[i+4]-z[i+2]) for i in (0,1)) == changes,
              "Check the two printed acuity series")
        print("User transcription of Figure 3 reproduced both changes.")
    check(tuple(sum(v) for v in changes) == (-1,-6), "Final vs first visit")
    print("Oxford illustration, last minus first: -1 and -6 letters.")
    expected = ((35,F(1800,191),16,0),(34,F(1850,191),16,0))
    if args.book:
        complete = [r for r in read_original(args.book) if r[4] is not None]
        actual = (paired_summary(complete), paired_summary(list(dict.fromkeys(complete))))
        check(actual == expected, "Ahn reference comparison")
        print("Ahn workbook reproduced both reference checks.")
    else:
        print("Summary only. Pass --book for a source replay.")
    for n, med, above, equal in expected:
        print(f"Ahn, {n} paired rows: median {float(med):.2f} percentage points, "
              f"{above} above 10, {equal} equal to 10.")


if __name__ == "__main__":
    main()
