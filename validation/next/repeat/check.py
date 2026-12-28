"""Independent simultaneous-count check for Tang repeat flags. Python stdlib."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ('wave,source,rule,loss_pct,n,flag_lo,flag_center,flag_hi,'
          'new_lo,new_center,new_hi').split(',')


def check(ok, context):
    if not ok:
        raise ValueError(context)


def load(tang, wave, source):
    with (tang / (source + '.csv')).open(encoding='ascii') as f:
        rows = [r for r in csv.DictReader(f) if r['wave'] == wave]
    n = 24 if (wave, source) == ('DA10_b', 'pairs') else 25
    index = 'mark' if source == 'pairs' else 'rank'
    check([int(r[index]) for r in rows] == list(range(1, n+1)), 'panel indices')
    if source == 'ranks':
        bands = [tuple(F(r[k]) for k in ('r_lo', 'r', 'r_hi')) for r in rows]
        check(all(list(seq) == sorted(seq) for seq in zip(*bands)), 'rank ordering')
    else:
        bands = [(F(r['s2_lo'])/F(r['s1_hi']), F(r['s2'])/F(r['s1']),
                  F(r['s2_hi'])/F(r['s1_lo'])) for r in rows]
    check(all(0 < lo <= mid <= hi for lo, mid, hi in bands), 'ratio constraints')
    return bands


def cells(lo, hi, cuts):
    """Point cells and interiors preserve strict inequalities."""
    x = sorted({lo, hi}.union(k for k in cuts if lo <= k <= hi))
    return x + [(a+b)/2 for a, b in zip(x, x[1:])]


def fixed_intervals(intervals, c, rule):
    # Direct counts of (flag now, flag now AND not previously flagged).
    k = F(4, 5) if rule == 'screen' else F(9, 11)
    flags = (lambda x: x <= k) if rule == 'screen' else (lambda x: x < k)
    low, high, new_low, new_high = 0, 0, 0, 0
    for a, b in intervals:
        states = [(flags(c*x), flags(c*x) and not flags(x))
                  for x in cells(a, b, [k, k/c])]
        flag, new = zip(*states)
        low += all(flag)
        high += any(flag)
        new_low += all(new)
        new_high += any(new)
    return low, high, new_low, new_high


def leave_out(intervals, c):
    """All joint (flagged, newly flagged) counts, one unperturbed comparator set.

    Condition on global second smallest t. For c < 1, a leave-one-out
    crossing is exactly c*x < t. Removing x > t retains t, and x <= t
    necessarily crosses since c*x < t. At c=1 and exactly two values
    at or below t, both cross when excluded. With >=3 at or below t,
    only values strictly below t cross.
    """
    low, high = [sorted(z)[1] for z in zip(*intervals)]
    possible = set()
    for t in cells(low, high, (x*d for pair in intervals for x in pair for d in (1, c))):
        # Each state counts values strictly below t, equal to t and scaled below t.
        dp = {(0, 0, 0)}
        for a, b in intervals:
            steps = {(int(x < t), int(x == t), int(c*x < t))
                     for x in cells(a, b, [t, t/c])}
            dp = {(l+i, m+j, f+k) for l, m, f in dp for i, j, k in steps if l+i <= 1}
            if not dp:
                break
        for l, m, f in dp:
            if l+m >= 2:
                before = 2 if l+m == 2 else l
                after = before if c == 1 else f
                # With c <= 1 flags can only be added. Same joint realization.
                possible.add((after, after-before))
    check(possible and all(d >= 0 for _, d in possible), 'threshold cells')
    return possible


def direct(values, c, rule):
    """Literal per-record definition, including ties at the held-out cutoff."""
    flags, new = 0, 0
    for i, x in enumerate(values):
        if rule == 'rank':
            k = sorted(values[:i]+values[i+1:])[1]
        else:
            k = F(4, 5) if rule == 'screen' else F(9, 11)
        def flag(v):
            return v <= k if rule == 'screen' else v < k
        flags += flag(c*x)
        new += flag(c*x) and not flag(x)
    return flags, new


def compute(tang):
    for wave, source in product(['DA10_b', 'PhNR_B'], ['ranks', 'pairs']):
        bands = load(tang, wave, source)
        intervals = [(a, b) for a, x, b in bands]
        nominal = [x for a, x, b in bands]
        for rule, loss in product(['screen', 'tolerance', 'rank'], [0, 10, 20, 25, 35, 50]):
            if rule == 'rank' and len(bands) != 25:
                continue
            c = F(100-loss, 100)
            center, new = direct(nominal, c, rule)
            if rule == 'rank':
                cases = leave_out(intervals, c)
                check((center, new) in cases, 'nominal rank state')
                flags, changes = zip(*cases)
                lo, hi, nlo, nhi = min(flags), max(flags), min(changes), max(changes)
            else:
                lo, hi, nlo, nhi = fixed_intervals(intervals, c, rule)
            check(lo <= center <= hi and nlo <= new <= nhi, 'nominal not covered')
            yield (wave, source, rule, loss, len(bands), lo, center, hi, nlo, new, nhi)


def self_test():
    # Singleton cases use a direct leave-one-out sort for every record.
    for seq in product([F(1), F(2), F(3)], repeat=4):
        for c in (F(1), F(1, 2)):
            got = leave_out([(x, x) for x in seq], c)
            check(got == {direct(seq, c, 'rank')}, 'strict ties')
    # Both endpoints inclusive for chart intervals, cutoffs can be strict.
    k = F(9, 11)
    check(fixed_intervals([(k, k)], F(1), 'tolerance') == (0, 0, 0, 0), 'tolerance tie')
    check(fixed_intervals([(F(4, 5), F(4, 5))], F(1), 'screen') == (1, 1, 0, 0), 'screen tie')
    check(fixed_intervals([(k, k)], F(9, 10), 'tolerance') == (1, 1, 1, 1), 'new flag')
    # Only the tie between the 2nd and 3rd values changes initial count here.
    spans = [(F(1), F(1)), (F(2), F(3)), (F(3), F(3)), (F(5), F(5))]
    check(leave_out(spans, F(9, 10)) == {(2, 0), (3, 1), (3, 2)}, 'joint ambiguity')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--tang', type=Path, default=HERE.parent/'tang')
    cli.add_argument('--flags', type=Path, default=HERE/'flags.csv')
    cli.add_argument('--show', action='store_true', help='print generated rows instead of comparing')
    args = cli.parse_args()
    self_test()
    rows = [tuple(map(str, r)) for r in compute(args.tang)]
    if args.show:
        for row in [FIELDS, *rows]:
            print(','.join(row))
        return
    with args.flags.open(encoding='ascii') as f:
        reader = csv.reader(f)
        check(next(reader) == FIELDS, 'columns')
        stored = [tuple(row) for row in reader]
    check(len(rows) == len(set(r[:4] for r in rows)) == 66, 'scenario count')
    if sorted(rows) != sorted(stored):
        raise ValueError(f'generated-only {set(rows)-set(stored)}, file-only {set(stored)-set(rows)}')
    print('PASS repeat | 66 scenarios, direct held-out ranks and joint interval counts')


if __name__ == '__main__':
    main()
