"""Same-eye signs in Rodríguez-Bocanegra et al. (2021), Tables S1 and S2."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from pathlib import Path

# Numbers of animals by (eyes with fewer foci, eyes with thinner ONL).
# Each mask uses 1 for exposed, 2 for sham, 3 for both, 0 for neither.
# No animal numbers, source measurements or inferred physical laterality.
GROUPS = (
    {(1, 1): 1, (1, 0): 1, (2, 0): 1, (2, 3): 1},
    {(2, 3): 3, (3, 3): 1},
    {(2, 0): 2, (2, 3): 1, (2, 1): 1},
)
HASHES = (
    "57d38242d76ea7f0d86ed54571e8dd5fc15cb1b2cd5fa7e25f91618a9485fa16",
    "670ffa921adfe9fcaae6b5abbbb40b1b752c3c108b78aa8a0a38f2b22fe3c76e",
)


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def _source(path, table):
    """Read individual cells on each one-page table, skipping summary columns."""
    import pypdfium2
    path = Path(path)
    need(sha256(path.read_bytes()).hexdigest() == HASHES[table-1], f"Unexpected S{table} file")
    cols = {
        1: [(221,293), (293,344), (434,485), (575,627), (716,778)],
        2: [(200,272), (272,323), (416,468), (570,622),
            (725,776), (869,921), (1014,1066)],
    }
    rows = {}
    with pypdfium2.PdfDocument(str(path)) as doc:
        need(len(doc) == 1, "Expected one page")
        page = doc[0]
        text = page.get_textpage()
        height = page.get_height()
        # Table coordinates in a 1.7 pixels/point rendering, origin upper left.
        for i in range(12):
            y = (250 if table == 1 else 274)+23.75*i
            cells = [text.get_text_bounded((l+1)/1.7, height-(y+22.8)/1.7,
                                           (r-1)/1.7, height-(y+1.2)/1.7).strip()
                     for l, r in cols[table]]
            animal = int(cells[0])
            need(animal == i+1 and animal not in rows, "Unexpected animal order")
            values = [Fraction(v)*10 for v in cells[1:]]
            need(all(v.denominator == 1 and v > 0 for v in values), "Unexpected measurement")
            rows[animal] = list(map(int, values))
    return rows


def read_pdfs(p1, p2):
    """Return (animal, group, role, h30, h90, t0, t30, t90), values in integer tenths."""
    h, t = _source(p1, 1), _source(p2, 2)
    need(h.keys() == t.keys() and len(h) == 12, "Unmatched animals")
    out = []
    for a in sorted(h):
        for i, role in enumerate(("sham", "exposed")):
            out.append((a, (a-1)//4+1, role, *h[a][2*i:2*i+2], *t[a][3*i:3*i+3]))
    return out


def check_sources(paths):
    eyes = read_pdfs(*paths)
    paired = {}
    ties = []
    for a, g, role, h30, h90, _, t30, t90 in eyes:
        bit = 2 if role == "sham" else 1
        pair = paired.setdefault((a,g), [0,0])
        if h30 > h90:
            pair[0] |= bit
        if t30 > t90:
            pair[1] |= bit
        if h30 == h90:
            ties.append(t90-t30)
        need(abs(t30-t90) > 1 and (h30 == h90 or abs(h30-h90) > 1), "Rounding margin")
    for g, saved in enumerate(GROUPS, start=1):
        observed = Counter(tuple(m) for (_, label), m in paired.items() if label == g)
        need(observed == saved, f"Group {g} sign counts")
    need(len(ties) == 1 and ties[0] > 1, "One focus tie with increased thickness")
    print("PASS source cells and 24 animal-condition joins, one focus tie on a thicker eye")


def summarize(rows):
    joint = [h & t for h, t in rows]
    return sum(bin(m).count("1") for m in joint), sum(m > 0 for m in joint)


def evaluate():
    possible = {(0, 0)}
    actual = []
    for g, counts in enumerate(GROUPS, start=1):
        pairs = list(Counter(counts).elements())
        need(len(pairs) == 4, "Expected four animals per group")
        actual.extend(pairs)
        h, t = zip(*pairs)
        # Permute the four full thickness pairs within a group. Keep roles and dates intact.
        local = {summarize(list(zip(h, order))) for order in permutations(t)}
        possible = {(x+a, y+b) for x, y in possible for a, b in local}
        print("Group", g, "joint decreases (eyes, animals)", summarize(pairs))
    need(possible == {(7, 6), (8, 7)} and summarize(actual) == (8, 7), "Possible links")
    swapped = [(h, 2*(t & 1) + (t >> 1)) for h, t in actual]
    need(summarize(swapped) == summarize(actual), "Global condition inversion")
    changed = sum(bool(h & t) != bool(h & other) for (h,t), (_,other) in zip(actual, swapped))
    need(changed == 2, "Changed contributors")
    mixed = {(0, 0)}
    for keep, swap in zip(actual, swapped):
        options = {summarize([keep]), summarize([swap])}
        mixed = {(x+a, y+b) for x, y in mixed for a, b in options}
    need(mixed == {(7,6), (8,7), (9,8)}, "Animal-specific condition inversion")
    print("S2 condition inversion changes two contributors, per-animal options", sorted(mixed))
    total = Counter()
    for label, bit, expected in (("sham",2,(6,4,0,2)), ("exposed",1,(2,1,6,3))):
        cells = Counter((bool(h & bit), bool(t & bit)) for h, t in actual)
        table = tuple(cells[h,t] for h in (True,False) for t in (True,False))
        need(table == expected, label)
        total.update(cells)
        print(label, "both, foci only, thickness only, neither", table)
    falls = total[True,True]+total[True,False]
    thin = total[True,True]+total[False,True]
    need((falls, thin) == (13, 14), "Marginals")

    def difference(joint, n):
        return Fraction(joint,n)-Fraction(thin-joint,24-n)

    for j, a in sorted(possible):
        print("Possible joint eyes", j, "animals", a, "difference", difference(j, falls))
    need(difference(7,13) == Fraction(-14,143) and difference(8,13) == Fraction(10,143),
         "Missing-key contrast")
    need(difference(8,14) == Fraction(-1,35), "Tie contrast")
    print("One focus tie reclassified as a fall, difference", difference(8,14))


def main():
    cli = ArgumentParser()
    cli.add_argument("--source", type=Path, nargs=2, metavar=("S1", "S2"))
    args = cli.parse_args()
    if args.source:
        check_sources(args.source)
    evaluate()


if __name__ == "__main__":
    main()
