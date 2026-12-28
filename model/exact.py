"""Sharp sensitivity results for a hypothetical missed structural grade."""
from itertools import combinations_with_replacement
from collections import Counter
import argparse
from eyes import (Setting, Score, spectrum, marks, record, MICE, READINGS,
                  edge, FORBID, RULES, csvtext, check_or_write, add, start)

CASES = ('free', 'a', 'b', 'c', 'ac', 'bc')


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
                    a = spectrum(q, k)
                    grid.append(summary(q, k, a))
                    if k == 4:
                        for n in sorted(a):
                            costs.append(dict(case=case, cap=cap, cut=cut,
                                              explained=n, **a[n][0]._asdict()))
    grid.sort(key=lambda r: (r['reading'], CASES.index(r['case']), r['cap'], r['cut']))
    def include(name, q, k=4, mice=MICE, save=False):
        a = spectrum(q, k, mice)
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
