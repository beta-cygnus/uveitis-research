"""Independent Shayan coverage check, with no import from select_eyes.py.

Proof conditional on ten common eye slots, free cross-panel permutation and
separate marker intervals. The linear calibration is monotone or constant
in each coordinate with the others fixed (ordered ticks). Its extrema lie
at endpoints even when the marker crosses a tick. A missing thickness slot
has the entire nonnegative range for distance from baseline.

For each two-date permutation, disjoint edges mean that all forced events
can attain their lower count simultaneously and all possible events their
upper count. The bitmask assignment enumerates every permutation by its
used slots. For cross-modality intersections any placement of a set of
given size has the same possibilities after relabeling. Enumerate those
placements explicitly. Intersections are monotone in each set size, so
only the marginal extrema are needed, even for a noncontiguous count set.

For a near-baseline eye to miss a candidate common deficit d, some week
must have a reading strictly below d. Match distinct such readings to the
selected eyes, allowing any week to provide a counterexample. Any covering
matching can be completed by filling unused positions in each week in
arbitrary order. Failure of coverage thus proves that some selected eye
must reach at least d every week. The guarantee is zero-coded if no positive
d is forced. These are plot sensitivities, not a reconstruction or error law.
"""
import argparse
import csv
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERIES = {'Reg-2.3': 'A', 'Vit_D-15': 'B'}
# (top tick px, bottom tick px, top value, bottom value).
# ERG values are already losses, OCT values are signed deviations.
TICKS = {
    'oct': {8: ('692.5', '929.5', 15, 0), 12: ('693.5', '929.5', 20, -10)},
    'erg': {8: ('649.3', '882.2', -200, 300), 10: ('1027.9', '1276.2', -300, 300),
            12: ('1420.2', '1668.3', -100, 300)},
}
SIZE = 10


def require(ok, message):
    if not ok:
        raise ValueError(message)


def observations(root):
    result = {}

    def read(name):
        with (root / name).open(encoding='utf-8-sig') as f:
            return list(csv.DictReader(f))

    for source, sense, mode in [('thickness/positions.csv', 'oct', 1),
                                ('thickqa/dots.csv', 'oct', 2),
                                ('mouse/marks.csv', 'erg', 1),
                                ('errors/centres.csv', 'erg', 2)]:
        rows = read(source)
        for name, code in SERIES.items():
            for week in TICKS[sense]:
                if mode == 1:
                    ys = [int(r['y']) for r in rows
                          if int(r['week']) == week and r['series'] == name
                          and r.get('figure', '4') == '4']
                elif sense == 'oct':
                    ys = [int(r['y_px']) for r in rows if r['bar'] == str(week)+code.lower()]
                else:
                    row, = [r for r in rows if r['wave'] == 'DA_b'
                            and r['bar'] == code and int(r['week']) == week]
                    ys = [int(row['y'+str(i)]) for i in range(1, SIZE+1)]
                expected = 8 if (name, week) == ('Reg-2.3', 12) else 9
                require(len(ys) == (expected if sense == 'oct' else SIZE), 'marker count')
                result[name, mode, sense, week] = ys
    return result


def interval(sense, week, y, p):
    a, b, va, vb = TICKS[sense][week]
    # Linear interpolation in barycentric form. Use exact decimal anchors.
    candidates = []
    for da, db, dy in product((-p, p), repeat=3):
        left, right, dot = F(a)+da, F(b)+db, y+dy
        candidates.append(((right-dot)*va+(dot-left)*vb)/(right-left))
    if sense == 'erg':
        return min(candidates), max(candidates)
    distances = list(map(abs, candidates))
    if min(candidates) <= 0 <= max(candidates):
        distances.append(F(0))
    return min(distances), max(distances)


def assignment(x, y, cutoff):
    """Min/max matching count for x > y at zero, x-y >= cutoff otherwise."""
    require(len(x) == len(y), 'unequal schedule lengths')

    def flags(a, b):
        return int(a-b >= cutoff if cutoff else a > b)

    dp = {0: (0, 0)}
    for lo, hi in x:
        possible = [(flags(lo, end), flags(hi, start)) for start, end in y]
        nxt = {}
        for mask, (low, high) in dp.items():
            for i, (minimum, maximum) in enumerate(possible):
                key = mask | (1 << i)
                if key != mask:
                    before, after = nxt.get(key, (len(x)+1, -1))
                    nxt[key] = min(before, low+minimum), max(after, high+maximum)
        dp = nxt
    return dp[(1 << len(x))-1]


@cache
def sizes(a, b):
    first = (1 << a)-1
    all_sizes = [(first & m).bit_count() for m in range(1 << SIZE) if m.bit_count() == b]
    return min(all_sizes), max(all_sizes)


def meet(*bounds):
    low = high = SIZE
    for a, b in bounds:
        low, high = sizes(low, a)[0], sizes(high, b)[1]
    return low, high


def forced_minimum(chosen, weeks):
    """Maximize over candidate cutoffs. Mask reached means all its eyes can escape."""
    if not chosen:
        return '0.00'
    readings = [a for week in weeks for a, _ in week]
    for d in sorted({x for x in readings if x > 0}, reverse=True):
        first = (1 << chosen)-1
        covered = {0}
        for r in readings:
            if r < d:
                covered |= {used | 1 << i for used in covered for i in range(chosen)}
                if first in covered:
                    break
        if first not in covered:
            pennies = d*100//1
            return f'{pennies//100}.{pennies%100:02d}'
    return '0.00'


def compare_subset(a, b):
    """All compatible skipped-count fractions, two eyes per mouse, one broken link."""
    # Minimum fraction at minimum positive persistent size: adding a persistent
    # slot can increase the unavoidable overlap by one unless it is still zero.
    n, p = a[0], b[0]
    first = (1 << n)-1
    cases = {first & s for s in range(1 << SIZE) if s.bit_count() == p}
    broken = min((m & ~(1 << j)).bit_count() for m in cases for j in range(SIZE))
    mice = min(sum(bool(m & (3 << j)) for j in range(0, SIZE, 2)) for m in cases)
    # Relabeling slots allows any arrangement into paired animals.
    k = min(m.bit_count() for m in cases)
    pct = '' if p == 0 else f'{k*1000//p/10:.1f}'
    return broken, mice, pct


def scenarios(obs):
    # A missing distance may be arbitrarily large. This finite endpoint exceeds
    # every resolved distance and every band, and permits either ordering.
    missing = (F(0), F(100))
    for name, mode, pad in product(SERIES, [1, 2], range(5)):
        panels = {}
        for sense, axes in TICKS.items():
            for w in axes:
                data = [interval(sense, w, y, pad) for y in obs[name, mode, sense, w]]
                if sense == 'oct':
                    require(all(b < missing[1] for a, b in data), 'missing range')
                    data.extend([missing]*(SIZE-len(data)))
                panels[sense, w] = data
        early, late = (panels['oct', w] for w in (8, 12))
        closer = assignment(early, late, 0)
        further = {m: assignment(panels['erg', 12], panels['erg', 8], m) for m in [0, 25, 50]}
        for band, labels in product([3, 4, 5, 6], [(8, 12), (8, 10, 12)]):
            near = sum(b <= band for a, b in late), sum(a <= band for a, b in late)
            weeks = [panels['erg', w] for w in labels]
            floor = forced_minimum(near[0], weeks)
            for m in [0, 25, 50]:
                def event(value):
                    return value >= m if m else value > 0
                persist = meet(*[(sum(event(a) for a, b in week),
                                  sum(event(b) for a, b in week)) for week in weeks])
                skipped = meet(near, persist)
                key = name, mode, pad, band, '+'.join(map(str, labels)), m
                vals = (*near, *persist, *skipped, *compare_subset(near, persist), floor,
                        *closer, *meet(closer, persist), *further[m], *meet(closer, further[m]))
                yield tuple(map(str, key)), tuple(map(str, vals))


def tests():
    # Two unknown slots in different panels need not belong to the same eye.
    any_distance = (0, 100)
    zero, one = (0, 0), (1, 1)
    require(assignment([one, any_distance], [one, any_distance], 0) == (0, 2), 'unknown')
    require(assignment([zero, zero], [zero, any_distance], 0) == (0, 0), 'strict floor')
    require(assignment([one, one], [zero, one], 1) == (1, 1), 'inclusive equality')
    require(assignment([one, one], [one, one], 0) == (0, 0), 'tie')
    # At most two distinct selected eyes can use the zero in the two weeks.
    toy = [[zero, one, one], [zero, one, one]]
    require(forced_minimum(2, toy) == '0.00', 'counterexample')
    require(forced_minimum(3, toy) == '1.00', 'bottleneck')
    require(interval('oct', 8, 922, 4)[0] == 0, 'axis crossing')
    require(meet((6, 7), (9, 10), (8, 9)) == (3, 7), 'three sets')


def main():
    cli = argparse.ArgumentParser(description='Check all 480 selection bounds by slot assignment.')
    cli.add_argument('--root', type=Path, default=HERE.parents[2])
    args = cli.parse_args()
    tests()
    names = ('series,reading,pixels,band_um,weeks,loss_uv,in_band_min,in_band_max,'
             'persistent_min,persistent_max,skipped_min,skipped_max,one_link_lost_min,'
             'animal_min,min_pct_persistent_skipped,guaranteed_one_uv,closer_min,closer_max,'
             'closer_persistent_min,closer_persistent_max,further_loss_min,further_loss_max,'
             'closer_further_loss_min,closer_further_loss_max').split(',')
    expected = dict(scenarios(observations(args.root)))
    require(len(expected) == 480, 'scenario roster')
    file = args.root/'validation/next/selection/omissions.csv'
    with file.open(encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        require(next(reader) == names, 'schema')
        for row in reader:
            key = tuple(row[:6])
            require(key in expected and len(row) == len(names), f'duplicate or unknown {key}')
            for what, val, target in zip(names[6:], row[6:], expected.pop(key)):
                require(val == target, f'{key} {what} stored {val} checked {target}')
    require(not expected, 'incomplete scenario table')
    print('PASS 480 selection scenarios, 18 fields each | assignments, unknowns, deficit guarantee')


if __name__ == '__main__':
    main()
