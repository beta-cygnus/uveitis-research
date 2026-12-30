"""Same-eye Kiel contrast sensitivity. Only aggregate results are printed."""
import argparse
import json
from math import inf
from pathlib import Path
from statistics import median
from check import ND, NA, read, require

# Day, rank nondetection above measured scores, allow 3.42 as a floor.
# Full paired median interval, envelope after four mouse deletions (all
# in thousandths of a percentage point), and deletions permitting zero.
EXPECTED = {
    (13, True,  False): (-inf, -13275, -inf, -1280, 0),
    (13, True,  True):  (-inf, -13275, -inf,   430, 2),
    (13, False, False): (-inf,  47785, -inf, 70270, 4),
    (13, False, True):  (-inf,  47785, -inf, 70270, 4),
    (10, True,  False): (41375, 41375, 16565, 65140, 0),
    (10, True,  True):  (41375, 41375, 16565, 65140, 0),
    (10, False, False): ( 5885, 41375,   855, 65140, 0),
    (10, False, True):  ( 5885, 41375,  -855, 65140, 2),
}


def limits(c, ordered, floor):
    # Nonnegative score extension. Infinities are directions, never observations.
    if c == NA:
        return 0, inf
    if c == ND:
        return (99720 if ordered else 0), inf
    require(342 <= c <= 9387, "Unexpected numeric score")
    return (0 if floor and c == 342 else 10*c), 10*c


def change(pair, ordered, floor):
    (a,b), (c,d) = (limits(x, ordered, floor) for x in pair)
    return c-b, d-a


def result(pairs, ordered, floor):
    mice = {m for m,s in pairs}
    require(len(pairs) == 8 and len(mice) == 4, "Returning roster")
    changes = [(m, change(pair, ordered, floor)) for (m,s),pair in pairs.items()]

    def band(exclude=None):
        rows = [d for m,d in changes if m != exclude]
        require(len(rows) == (8 if exclude is None else 6), "Whole mouse deletion")
        # Endpoints are multiples of 10 or infinite. Halves here are exact.
        return tuple(map(median, zip(*rows)))

    deletions = [band(m) for m in mice]
    return (*band(), min(a for a,b in deletions), max(b for a,b in deletions),
            sum(a <= 0 <= b for a,b in deletions))


def verify(path):
    import pypdfium2
    records = read(path)  # checks PDF digest and all 147 eye-visit keys
    with pypdfium2.PdfDocument(str(path)) as doc:
        for p, phrases in {21:['99,72%', 'höchstmöglichen Kontrast'],
                           23:['93,87', '3,42'], 39:['kleiner als 0,122 cpd'],
                           84:['999 = bei 99,72%', '777 = nicht getestet']}.items():
            page = doc[p-1]
            text = ' '.join(page.get_textpage().get_text_bounded().split())
            require(all(x in text for x in phrases), "Check score definitions")
    visits = {day:{(m,s):(g,a,c) for (m,s,t),(gr,g,a,c) in records.items()
                   if t == idx and gr == 1} for idx,day in [(2,10),(3,13),(4,18)]}
    last = visits[18]
    for day, n in [(10,0), (13,6), (18,2)]:
        rows = [visits[day][k] for k in last]
        require(sum(c == ND for g,a,c in rows) == n and
                all(c != NA and (c != ND or a == 0) for g,a,c in rows), "Acuity gate")
    for day in [13,10]:
        ref = visits[day]
        pairs = {k:(ref[k][2], last[k][2]) for k in last}
        lower = {k for k in last if last[k][0] < ref[k][0]}
        higher = {k for k in last if last[k][0] > ref[k][0]}
        require((len(lower),len(higher)) == ((4,2) if day == 13 else (0,8)), "Fundus interval")
        for key, expected in EXPECTED.items():
            if key[0] == day:
                require(result(pairs, *key[1:]) == expected, "Contrast median or deletions")
        d = {k:change(pair, True, False) for k,pair in pairs.items()}
        falls = {k for k,(a,b) in d.items() if b < 0}
        rises = {k for k,(a,b) in d.items() if a > 0}
        require((len(falls),len(rises),sum(v == (0,0) for v in d.values())) ==
                ((5,0,1) if day == 13 else (0,7,1)), "Paired directions")
        if day == 13:
            new = {k for k,(a,b) in pairs.items() if a == ND and b != ND}
            numeric = {k for k,pair in pairs.items() if ND not in pair}
            require(len(new) == 4 and new <= falls and len(new & lower) == 3
                    and len(numeric) == 2 and not (numeric & lower), "New scores")
        else:
            numeric = [k for k in rises if ND not in pairs[k]]
            require(len(numeric) == 5 and len({m for m,s in numeric}) == 3, "Measured rises")
    print("Verified the source, eight linked eyes and all four mouse omissions.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", type=Path, help="Original Kiel dissertation, requires pypdfium2")
    args = cli.parse_args()
    if args.pdf:
        verify(args.pdf)
    else:
        print("Frozen aggregates only. Supply --pdf to recompute all intervals.")
    data = json.loads(Path(__file__).with_name("aggregate.json").read_text(encoding="utf-8"))
    require(data["EAU"]["13-18"]["numeric_contrast"] == [2,0,4,2] and
            data["late"]["threshold_pairs"] == [1,1,0], "Kiel aggregate check")
    require(limits(NA, True, False) == limits(NA, False, True) == (0,inf), "Untested code")
    print("From day | 999 | 3.42 | full bounds (pp) | deletion envelope (pp) | deletions allowing zero")
    for (day,ordered,floor),values in EXPECTED.items():
        print(day, "ranked" if ordered else "unknown", "floor" if floor else "printed",
              *(f"{x/1000:+.3f}" for x in values[:4]), values[4])
