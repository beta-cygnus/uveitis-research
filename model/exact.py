"""Sharp sensitivity results for a hypothetical missed structural grade."""
from itertools import combinations_with_replacement
from collections import Counter
from functools import lru_cache
import argparse
from eyes import (Setting, Score, marks, record, MICE, READINGS,
                  edge, FORBID, RULES, csvtext, check_or_write, add, start,
                  eligible, options, retain, one)

CASES = ('free', 'a', 'b', 'c', 'ac', 'bc')


@lru_cache(8192)
def _packed(flag, credit, inc):
    # Equal transition summaries share storage even across distinct pairs of states.
    # The reference cache can return integral floats from an equal custom curve.
    return flag, credit, int.from_bytes(bytes(map(int, inc)), 'big')


@lru_cache(2048)
def _layer(xs, ys):
    """Use the same ordered transition table across rules, restrictions and readings."""
    return tuple(tuple(_packed(*edge(x, y)) for x in xs) for y in ys)


@lru_cache(8192)
def _one(sequence, q):
    """The original per-mouse recurrence with additive, lexicographic byte costs.

    Every coordinate is nonnegative and at most eight per visit (two eyes,
    four points each). No carry is possible, so integer addition and ordering
    exactly implement componentwise addition and lexicographic comparison.
    Decode before combining animals. Retain the first witness on ties.
    """
    if 8*len(sequence) >= 256 or q.limit > 4 or any(type(u) is not int or u < 0 for u in q.curve):
        return one(sequence, q)
    block, index = FORBID[q.case], RULES.index(q.rule)
    xs = options(q, *sequence[0], len(sequence) == 1)
    dp = [[(0, int.from_bytes(bytes(map(int, start(x))), 'big'), (x,))] for x in xs]
    for i, visit in enumerate(sequence[1:], 1):
        ys = options(q, *visit, i == len(sequence)-1)
        after = []
        for y, column in zip(ys, _layer(xs, ys)):
            tab = {}
            for old, (flag, credit, inc) in zip(dp, column):
                if not old or flag & block:
                    continue
                delta = credit[index]
                for n, cost, path in old:
                    key, total = n+delta, cost+inc
                    if key not in tab or total < tab[key][0]:
                        tab[key] = (total, path+(y,))
            # Each predecessor list is scanned for many destinations, in insertion order.
            after.append([(n, value, history) for n, (value, history) in tab.items()])
        xs, dp = ys, after
    out = {}
    for table in dp:
        for n, cost, path in table:
            retain(out, n, tuple(cost.to_bytes(len(Score._fields), 'big')), path)
    return out


def _fast(q, reading=4, mice=MICE):
    """Same ordered animal join as spectrum, using the batched recurrence."""
    if q.reported and not eligible(reading):
        return {}
    result = {0: ((0,)*len(Score._fields), ())}
    for m in mice:
        joined = {}
        for j, (cost, history) in _one(record(m, reading), q).items():
            for k, (other, paths) in result.items():
                retain(joined, j+k, add(cost, other), paths+((m, history),))
        result = joined
    return {n: (Score(*cost), paths) for n, (cost, paths) in result.items()}


def summary(q, k, a, mice=MICE):
    return dict(reading=k, case=q.case, cap=q.cap, cut=q.cut,
                marked=sum(len(marks(record(m, k))) for m in mice),
                feasible=int(bool(a)), minimum=min(a) if a else '',
                maximum=max(a) if a else '', min_eye_visits_at_max=a[max(a)][0].changed if a else '')


def example(name, q, k, n, val):
    cost, hist = val
    ans = []
    for m, seq in hist:
        for i, x in enumerate(seq):
            prev = seq[i-1]
            event = edge(prev, x)[1][0] if i else 0
            ans.append(dict(example=name, reading=k, mouse=f'M{m}', week=i+1,
                            vL=x[0], vR=x[1], sL=x[2], sR=x[3], uL=x[4], uR=x[5],
                            tL=x[2]+x[4], tR=x[3]+x[5],
                            marked_from_previous=int(i in marks(record(m, k))),
                            strict_from_previous=event))
    return ans


def run():
    grid, costs, scenarios, stories = [], [], [], []
    for cap in (1, 2):
        for cut in range(1, 5):
            for case in CASES:
                q = Setting(cap, cut, case)
                for k in range(1, 9):
                    a = _fast(q, k)
                    grid.append(summary(q, k, a))
                    if k == 4:
                        for n in sorted(a):
                            costs.append(dict(case=case, cap=cap, cut=cut,
                                              explained=n, **a[n][0]._asdict()))
    grid.sort(key=lambda r: (r['reading'], CASES.index(r['case']), r['cap'], r['cut']))
    def include(name, q, k=4, mice=MICE, save=False):
        a = _fast(q, k, mice)
        scenarios.append(dict(name=name, target=q.rule, limit=q.limit,
                              reported=int(q.reported), curve=''.join(map(str,q.curve)),
                              **summary(q, k, a, mice),
                              **(a[max(a)][0]._asdict() if a else dict.fromkeys(Score._fields,''))))
        if save and a:
            stories.extend(example(name, q, k, max(a), a[max(a)]))
    include('no-offsets-in-grade', Setting(0,2), save=True)
    for case in FORBID:
        for cut in (1,2,3,4):
            include(f'one-{case}-{cut}', Setting(1,cut,case),
                    save=cut == 2 and case in ('free','bc','linked','linked_bc','allflat'))
    for cap in (1,2):
        for cut in (1,2,3,4):
            for rule in RULES[1:]:
                include(f'{rule}-{cap}-{cut}', Setting(cap,cut,rule=rule))
            for case in ('free','bc'):
                include(f'latent3-{case}-{cap}-{cut}', Setting(cap,cut,case,limit=3))
            if cap == 2:
                include(f'two-free-{cut}', Setting(cap,cut), save=cut==2)
    for k in range(1,9):
        include(f'scale-only-{k}', Setting(reported=False), k)
    for m in MICE:
        include(f'omit-M{m}', Setting(), mice=tuple(i for i in MICE if m!=i))
    # Each curve is fixed across eyes, mice, and weeks. No clipping at the 4 ceiling.
    for tail in combinations_with_replacement(range(3),4):
        curve=(0,)+tail
        for case in ('free','a','b','c','ac','bc'):
            include('curve-'+''.join(map(str,curve))+'-'+case,
                    Setting(max(curve), next((i for i,x in enumerate(curve) if x),5),
                            case, curve=curve), save=case=='free')
    # Separate the cost of numerically recoding from the opportunity for recognition.
    return {'grid.csv':csvtext(grid), 'costs.csv':csvtext(costs),
            'scenarios.csv':csvtext(scenarios), 'histories.csv':csvtext(stories)}


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    opt=p.parse_args()
    check_or_write(run(), opt.write)
