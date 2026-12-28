"""Check two plots of the same clinical series. No raw rows or add-on packages."""
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
from itertools import combinations_with_replacement, product, permutations
from pathlib import Path
from zipfile import ZipFile

# Each day lists (bar top, upper cap) for the three strata, left to right.
# Figure 1, 700 x 480, y=424.5 at zero and 6 at 2.
MAIN = (
    ((372,342),(383,352),(372,349)), ((398,372),(404,383),(404,391)),
    ((398,383),(373,349),(414,404)), ((411,398),(404,383),(414,404)),
    ((359,334),(394,372),(394,372)), ((333,320),(373,356),(393,372)),
    ((320,299),(394,372),(393,372)), ((255,230),(373,356),(351,320)),
    ((281,223),(414,404),(372,349)), ((176,82),(404,391),(372,349)),
    ((189,139),(394,380),(372,344)), ((216,151),(394,380),(362,331)),
)
# S2 in the Zenodo deck, 1366 x 964, y=852.5 at zero and 15 at 2.5.
EXTRA = (
    ((769,673),(786,677),(769,686)), ((811,727),(820,745),(820,773)),
    ((811,763),(769,686),(836,799)), ((832,790),(820,745),(836,799)),
    ((748,668),(803,728),(803,728)), ((706,665),(769,710),(803,728)),
    ((685,617),(803,728),(803,728)), ((581,501),(769,710),(736,623)),
    ((622,437),(836,799),(769,686)), ((455,154),(820,774),(769,686)),
    ((476,316),(803,757),(769,667)), ((518,313),(803,757),(753,644)),
)
EYES = (0, 1, 2, 4, 6, 8)  # twice the monocular grades
RIGHT = {}
for r, l in product(EYES, repeat=2):
    RIGHT.setdefault(r+l, []).append(2*r)  # both summaries in quarter units


@lru_cache(None)
def grid(n):
    return tuple((q, sum(q), n*sum(x*x for x in q)-sum(q)**2)
                 for q in combinations_with_replacement(sorted(RIGHT), n))


def profiles(group, date, radius, main="SE", extra="SD"):
    """Test squared error lengths in integer pixels scaled by 16*n."""
    n = (4,5,5)[group]
    samples = []
    for q, total, ss in grid(n):
        for rows, zero4, scale4, mode in ((MAIN,1698,837,main), (EXTRA,3410,1340,extra)):
            if mode is None:
                continue
            bar, cap = rows[date][group]
            h = 16*n
            top = zero4*(4*n)-scale4*total
            if abs(top-h*bar) > h*radius:
                break
            if mode == "mean":
                continue
            # arm² = scale² * [n sum(q²) - sum(q)²] / [16 n (n-1)] for SD
            value = scale4**2 * ss * (1 if mode == "SE" else n)
            left = max(0, top-h*(cap+radius))
            right = top-h*(cap-radius)
            if right < 0 or not left**2*(n-1) <= value <= right**2*(n-1):
                break
        else:
            samples.append(q)
    return tuple(samples)


def possible(days, positives, right, step):
    """Track only terminal positives which have not yet experienced a decline."""
    def values(day):
        options = set()
        for profile in day:
            if right:
                options.update(tuple(sorted(v)) for v in product(*(RIGHT[q] for q in profile)))
            else:
                options.add(profile)
        return options
    def choices(current, k):
        return {p for v in current for p in permutations(v,k)}
    ongoing = {tuple(sorted(p)) for p in choices(values(days[0]), positives)}
    for day in days[1:]:
        tomorrow = set()
        current = values(day)
        for k in set(map(len, ongoing)):
            next_values = choices(current, k)
            for old in ongoing:
                if len(old) == k:
                    for new in next_values:
                        tomorrow.add(tuple(sorted(y for x,y in zip(old,new) if x-y < step)))
        ongoing = tomorrow
    return {positives-len(p) for p in ongoing}


def combined(panels, right, step):
    feasible = {0}
    for days, h in zip(panels, (4,1,1), strict=True):
        group = possible(days, h, right, step)
        feasible = {p+q for p in feasible for q in group}
    return tuple(sorted(feasible))


def can_swap(days, h):
    """Find h terminal positives with one monotone side and a late opposite fall."""
    menus = [sorted({v for q in day for v in permutations(q, h)}) for day in days]

    @lru_cache(None)
    def search(i, state):
        if i == len(days):
            return all(hit for _, _, hit in state)
        for sums in menus[i]:
            for side in product(*(RIGHT[s] for s in sums)):
                if any(x < old[0] for x, old in zip(side, state)):
                    continue
                new = []
                for total, x, (_, previous, hit) in zip(sums, side, state):
                    other = 2*total - x  # 4 times the other monocular grade
                    if x not in RIGHT[total] or other not in RIGHT[total]:
                        raise ValueError("Illegal split")
                    new.append((x, other, hit or (i+3 > 10 and previous-other >= 4)))
                if search(i+1, tuple(sorted(new))):
                    return True
        return False
    return search(0, ((0,0,False),)*h)


def verify(ok):
    if not ok:
        raise ValueError("Clinical figure check failed")


def run():
    def panel(r, main, extra):
        return [[profiles(i, t, r, main, extra) for t in range(12)] for i in range(3)]
    def filled(p):
        return sum(bool(day) for group in p for day in group)
    reference = panel(2, "SE", "SD")
    verify(filled(reference) == 36)
    for r in (2,4):
        joint = panel(r, "SE", "SD")
        verify(joint == reference == panel(r, None, "SD"))
        if r == 2:
            verify(joint == panel(r, "SE", None))
        verify(sum(len(x) == 1 for group in joint for x in group) == 32)
        swapped = [filled(panel(r, "SD", None)), filled(panel(r, None, "SE"))]
        verify(swapped == ([2,10] if r == 2 else [6,10]))
        print("Radius", r, "jointly feasible 36/36, wrong-convention fits", swapped)
    # The first two nonzero rats at day 3 cannot both keep their values by day 5.
    verify(reference[0][0] == ((0,0,2,2),) and reference[0][2] == ((0,0,1,1),))
    for days, h in zip(reference, (4,1,1), strict=True):
        verify(can_swap(days, h))
    print("Same unlabelled histories admit 0 to 6 right-eye falls by fixed side swaps.")
    means = panel(2, "mean", "mean")
    verify(means == panel(4, "mean", "mean"))
    # Right-eye extremes follow directly from the swap witness even for means alone.
    for label, table, expected in (
            ("Both plots", reference, ((2,6),(0,4))),
            ("Late window", [d[7:] for d in reference], ((2,6),(0,4))),
            ("Means only", means, ((1,6),(0,6)))):
        for step, (lo,hi) in zip((1,4), expected, strict=True):
            if label != "Means only":
                verify(combined(table, True, step) == tuple(range(7)))
            verify(combined(table, False, step) == tuple(range(lo,hi+1)))
            print(label, "quarter-step threshold", step, "bilateral", lo, "to", hi)
    print("PASS repeated clinical summaries and conditional trajectory bounds.")


def pinned(path, expected):
    if path:
        verify(sha256(path.read_bytes()).hexdigest() == expected)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--deck", type=Path, help="Optional Zenodo Supplemental_figures.pptx")
    cli.add_argument("--main", type=Path, help="Optional PMC Figure 1 JPEG")
    cli.add_argument("--s2", type=Path, help="Optional PLOS S2 TIFF")
    args = cli.parse_args()
    pinned(args.main, "34c1cbd6d0b836595da997b157316ed09b44eb5ac44f369d1293a910fc8a2b49")
    pinned(args.s2, "a038099047a3c0a437c5e3176f8cf004880e69c732094c9c2df54bad89ab75bc")
    pinned(args.deck, "5d1d89042a11588f4ce17bd9df2f3e16b8fe6817f441762c96a7d8531df5f7d7")
    if args.deck:
        with ZipFile(args.deck) as deck:
            verify(sha256(deck.read("ppt/media/image2.png")).hexdigest() ==
                   "b913ad90bf625f37f0293e7285cfc5bdb9db09273600b342c035efc97a2c700c")
    run()
