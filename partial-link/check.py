"""Retrospective case abstraction, one dog. Python 3.9+, standard library only."""
import argparse
import csv
import hashlib
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SHA = "cade8f78ecc034dfc4889f48cf54e12c95b37db9b4ee82906b49b4a7c05264ad"


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify_source(path):
    data = path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == SHA, "Wrong XML version")
    doc = ET.fromstring(data)
    pars = doc.findall(".//body/sec[@id='sec2']/p")
    # Locators for manual review. Do not infer absence from omitted grades.
    cues = {2: ("trace", "synechiae", "fundus", "crystalline"),
            4: ("8 weeks", "mild", "persisted", "unremarkable"),
            5: ("9 weeks", "flare", "normal fundus"),
            7: ("12 weeks", "flare", "depigmentation"),
            8: ("9 months", "absent", "1+", "static", "progressed", "normal fundus")}
    for n, markers in cues.items():
        p = " ".join("".join(pars[n - 1].itertext()).split()).lower()
        check(" ou" in p and all(k in p for k in markers), "Source locator mismatch")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--xml", type=Path)
    args = ap.parse_args()
    if args.xml:
        verify_source(args.xml)
        print("PASS source digest and five bilateral paragraph locators")
    with (HERE / "visits.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    check([r["visit"] for r in rows] == ["initial", "week8", "week9", "week12", "month9"],
          "Unexpected examinations")
    check([r["section2_paragraph"] for r in rows] == list("24578") and
          all(r["scope"] == "both" for r in rows), "Linkage error")
    no_flare = [r for r in rows if r["flare"] == "absent"]
    check([r["cells"] for r in no_flare] == ["", "", "1+"], "Unreported cell grade altered")
    check(no_flare[-1]["posterior_synechiae"] == "static" and
          no_flare[-1]["corneal_crystals"] == "mild_progression" and
          no_flare[-1]["fundus"] == "normal", "Misassigned compartment")
    possible = [sum(v) for v in product(*[
        [0, 1] if not r["cells"] else [int(r["cells"] != "absent")] for r in no_flare])]
    check(set(possible) == {1, 2, 3}, "Unexpected logical bounds")
    print("PASS 1 dog, 3 bilateral visits without flare, 1 cell-positive and 2 ungraded")


if __name__ == "__main__":
    main()
