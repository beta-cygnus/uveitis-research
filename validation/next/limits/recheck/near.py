"""Information lost in the published scale. Optional check of E356 source cells."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from fractions import Fraction as Q
from itertools import combinations
from xml.etree import ElementTree as ET
from zipfile import ZipFile

BOOK = "8c7ecc9d5605e1177bdebbac6c2a7930125dc7f867e3227aeddc48c3bb2e264f"


def require(test):
    if not test:
        raise ValueError("Unexpected scale or publication data")


def workbook(path):
    # Jebson et al. Nat Commun. doi:10.1038/s41467-025-68264-5 (CC BY 4.0).
    # Only two figure sheets and the index of strings are needed.
    require(sha256(path.read_bytes()).hexdigest() == BOOK)
    with ZipFile(path) as f:
        def xml(name):
            return ET.fromstring(f.read("xl/"+name+".xml"))
        names = [n.get("name") for n in xml("workbook").findall(".//{*}sheet")]
        strings = ["".join(e.itertext()) for e in xml("sharedStrings").findall("{*}si")]
        for i, expected in [(7, [(7, 7, 70), (8, 0, 0)]), (8, [(7, 7, 85), (7, 2, 20)])]:
            require(names[i-1] == f"FIGURE {i}")
            vals = {}
            for cell in xml(f"worksheets/sheet{i}").findall(".//{*}c"):
                s = cell.findtext("{*}v")
                if s is not None:
                    vals[cell.get("r")] = strings[int(s)] if cell.get("t") == "s" else s
            require(vals["D2"] == "Yes" and vals["E2"] == "No")
            for col, row, target in zip("GH", "34", expected):
                raw = [int(v) for k, v in vals.items() if k[0] == col and k[1:].isdigit() and int(k[1:]) >= 4]
                require(all(0 <= v <= 5 for v in raw))
                observed = len(raw), sum(v > 0 for v in raw), int(vals["D"+row])
                require(observed == target and int(vals["E"+row]) == 100-target[2])
                print(i, col, "values, positive, adjacent yes cell", observed)


def flare():
    # Liber Table 2 (2015, p.83), only margins consistent with the prose.
    # Conditional assumptions: same 14, exactly four new structural events.
    earlier = [0]*3 + [1]*6 + [2]*5
    possibilities = {False: set(), True: set()}
    for highest, in combinations(range(14), 1):
        for middle in combinations((i for i in range(14) if i != highest), 4):
            later = [2 if i == highest else int(i in middle) for i in range(14)]
            n = sum(x > y for x, y in zip(earlier, later))
            possibilities[False].add(n)
            if all(x >= y for x, y in zip(earlier, later)):
                possibilities[True].add(n)
    for monotone, counts in possibilities.items():
        require(counts == set(range(6, 11 if monotone else 12)))
        joint = {(n, h) for n in counts for h in range(5) if h <= n and 4-h <= 14-n}
        require({h for n, h in joint} == set(range(5)))
        rd = {Q(h, n)-Q(4-h, 14-n) for n, h in joint}
        require((min(rd), max(rd)) == (-1, Q(2, 3)))
        print("Flare, no worsening assumed", monotone, "falls", sorted(counts),
              "overlap 0 to 4, risk difference bounds", min(rd), max(rd))


def main():
    parser = ArgumentParser()
    parser.add_argument("--book", type=Path, help="optional E356 source data")
    args = parser.parse_args()
    # Eight half-step scores for the two eyes. Fix one structural score.
    # The other seven sum to any integer in [0,70] on a doubled scale.
    other = {0}
    for _ in range(7):
        other = {x+y for x in other for y in range(11)}
    require(other == set(range(71)))
    full = []
    for ticks in range(81):
        possible = {x for x in range(11) if ticks-x in other}
        require(possible == set(range(max(0, ticks-70), min(10, ticks)+1)))
        if len(possible) == 11:
            full.append(ticks/4)
    require(full == [t/4 for t in range(10, 71)])
    before = (2, 2, 1, 1)
    after = ((1, .5, .5, 2), (1.5, 1.5, 1, 0))
    require(sum(before) == 6)
    require(all(sum(v) == 4 and v[1] < before[1] for v in after))
    require([v[-1]-before[-1] for v in after] == [1, -1])
    print("PASS scale", len(full), "of 81 totals allow every structural score")
    flare()
    if args.book:
        workbook(args.book)
        print("PASS E356 source, no key inference")


if __name__ == "__main__":
    main()
