"""Selected retrospective observations only. See README for primary page links."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path

# Original abstraction of Schalken et al. (1989), Tables 1 and 2, p. 169.
# One terminal tissue reading per side, each value coded 1 only for a reported
# 3+ to 4+ category. 0 does not establish that the retina was intact.
# (animal, side): (day, peripheral high, central high, vitreous assessable)
TISSUE = {
    ("64", "L"): (21, 0, 0, True),
    ("64", "R"): (21, 1, 0, True),
    ("70", "L"): (24, 1, 0, True),
    ("70", "R"): (24, 0, 0, True),
    ("76", "L"): (31, 1, 1, False),
    ("76", "R"): (31, 1, 0, True),
    ("77", "L"): (70, 0, 1, True),
    ("77", "R"): (70, 0, 1, True),
}
# L77. Earlier vitreous minus day-70 vitreous ordinal difference, by side.
# The last day is 1+ on BOTH sides, despite a misleading searchable transcription.
EARLIER = {24: (0, -1), 41: (1, 3), 48: (1, 1), 55: (0, 0)}
PAGES = {
    169: "7d68605b3d7ad0dcdb22c720ed29bb10155fcf283cdcfef432f7b7f4688841dc",
    171: "d602ebe51639c1816f7f7b111f310723fe8ef6f12dbefb8209722bc00b871895",
}


def verify(pages=None):
    if pages is not None:
        for n, digest in PAGES.items():
            if sha256((pages / f"{n}.png").read_bytes()).hexdigest() != digest:
                raise ValueError(f"Page {n} differs from the reviewed scan")
        print("Two source fingerprints match. Manual table reading is still required.")
    assert set(TISSUE) == set(product(("64", "70", "76", "77"), "LR"))
    by_zone = Counter((p, c) for _, p, c, _ in TISSUE.values())
    assert by_zone == {(0, 0): 2, (1, 0): 3, (0, 1): 2, (1, 1): 1}
    p = {key for key, (_, high, _, _) in TISSUE.items() if high}
    c = {key for key, (_, _, high, _) in TISSUE.items() if high}
    nv = {key for key, (_, _, _, seen) in TISSUE.items() if not seen}
    assert p & c == nv == {("76", "L")}
    assert len(p | c) == len(p) + len(c) - len(nv) == 6
    assert len({a for a, _ in p | c}) == 4
    assert len(p - nv) == 3 and len(c - nv) == 2
    print("Terminal eyes 8, peripheral high 4, central high 3, either 6, both 1.")
    print("Requiring a scorable vitreous leaves 7 eyes, either 5, both 0.")
    results = {}
    for start, before_minus_final in EARLIER.items():
        assert start < 70
        sides = {("77", side): d for side, d in zip("LR", before_minus_final)}
        assert all(TISSUE[k][0] == 70 and k not in nv for k in sides)
        fall = {k for k, d in sides.items() if d > 0}
        tie = {k for k, d in sides.items() if d == 0}
        rise = {k for k, d in sides.items() if d < 0}
        assert fall | tie | rise == set(sides)
        results[start] = tuple(map(len, (fall, tie, rise, fall & c, fall & p)))
        print(f"L77 day {start} to 70: fall, tie, rise, fall + central high, "
              f"fall + peripheral high = {results[start]}")
    assert results == {24: (0, 1, 1, 0, 0), 41: (2, 0, 0, 2, 0),
                       48: (2, 0, 0, 2, 0), 55: (0, 2, 0, 0, 0)}
    # Separate direct transcription of the two vitreous columns for cross-check.
    for j, series in enumerate(((1, 2, 2, 1, 1), (0, 4, 2, 1, 1))):
        assert [v - series[-1] for v in series[:-1]] == [v[j] for v in EARLIER.values()]
    print("PASS for the selected dates. No earlier tissue grade is available.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pages", type=Path, help="optional directory with 169.png and 171.png")
    verify(ap.parse_args().pages)
