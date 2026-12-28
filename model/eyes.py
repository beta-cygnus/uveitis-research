"""Integer histories compatible with Shome et al., 2023 (doi 10.3390/biomedicines11072022).

Run from any directory with Python 3.10+. No downloads or rewriting of data.
Eye order is arbitrary and kept fixed. A state x has six integers
(vL, vR, sL, sR, uL, uR). u is a hypothetical missed structural grade.
"""
from pathlib import Path
from itertools import product
from functools import lru_cache
from typing import NamedTuple
import csv

BASE = Path(__file__).resolve().parent
DATA = BASE.parent / 'source'
MICE = tuple(range(1, 7))


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def read_files():
    traces = {(r['panel'], int(r['mouse'][1:]), int(r['path'])):
              tuple(int(r['w' + str(i)]) for i in range(1, 13))
              for r in rows(DATA / 'paths.csv')}
    choices = {(r['panel'], int(r['reading'])): tuple(map(int, r['paths'].split('|')))
               for r in rows(DATA / 'readings.csv')}
    nominal = {r['panel']: int(r['reading']) for r in rows(DATA / 'readings.csv')
               if int(r['nominated'])}
    assert nominal == {'A3a': 1, 'A2d': 4, 'A3b': 10}
    return traces, choices, nominal


TRACES, CHOICES, NOMINAL = read_files()


def trace(m, panel, reading=None):
    version = CHOICES[panel, reading or NOMINAL[panel]][m-1]
    return TRACES[panel, m, version]


def record(m, reading=4):
    return tuple(zip(trace(m, 'A3a'), trace(m, 'A2d', reading)))


def split(n, limit):
    return tuple((a, n-a) for a in range(max(n-limit, 0), min(n, limit)+1))


def terminal_min(s):
    return min(pair.count(3) for pair in split(s, 3))


def eligible(reading):
    # This factorization is specific to the six observed trajectories.
    # Check the condition before treating individual mouse paths as independent.
    finals = [record(m, reading)[-1][1] for m in MICE]
    minimum = sum(terminal_min(s) for s in finals)
    if minimum < 6:
        raise ValueError('Terminal count needs joint optimization')
    return minimum == 6


READINGS = tuple(k for k in range(1, 9) if eligible(k))


def marked(a, b):
    return b[0] < a[0] and b[1] > a[1]


def marks(sequence):
    return tuple(i for i, (a, b) in enumerate(zip(sequence, sequence[1:]), 1)
                 if marked(a, b))


class Setting(NamedTuple):
    cap: int = 1
    cut: int = 2
    case: str = 'free'
    limit: int = 4
    reported: bool = True
    curve: tuple = ()
    rule: str = 'strict'


class Score(NamedTuple):
    changed: int
    points: int
    new_falls: int
    falls: int
    opposed: int
    new_events: int
    residual: int
    ties: int
    reversals: int
    offsets: int


def observed(v, s, last=False, reported=True):
    for vs in split(v, 4):
        for ss in split(s, 3 if reported else 4):
            if last and reported and ss.count(3) != terminal_min(s):
                continue
            yield vs+ss


@lru_cache(None)
def vertices(v, s, last, cap, cut, reported, limit, curve):
    result = []
    for x in observed(v, s, last, reported):
        opts = []
        for i in (0, 1):
            if curve:
                u = curve[x[i]]
                opts.append((u,) if x[2+i]+u <= limit else ())
            else:
                high = (cap if x[i] >= cut else 0)
                opts.append(range(min(limit - x[2+i], high) + 1))
        for u in product(*opts):
            result.append(x+u)
    return tuple(result)


def options(q, v, s, last=False):
    return vertices(v, s, last, q.cap, q.cut, q.reported, q.limit, q.curve)


# Bit flags exclude transitions when a scenario imposes the corresponding restriction.
NEW, FALL, OFF, DECOUPLED, NEW_EVENT, MIXED = 1, 2, 4, 8, 16, 32
FORBID = {'free': 0, 'a': NEW, 'b': FALL, 'c': OFF, 'ac': NEW | OFF, 'bc': FALL | OFF,
          'linked': DECOUPLED, 'linked_bc': DECOUPLED | OFF | FALL,
          'nonew': NEW | NEW_EVENT, 'pure': NEW | NEW_EVENT | MIXED | OFF,
          'allflat': NEW_EVENT | OFF | FALL | MIXED}


@lru_cache(260000)
def edge(x, y):
    v, w, s, r, u, z = (b-a for a, b in zip(x, y))
    t, p = s+u, r+z
    rise = v+w < 0 and s+r > 0
    off = (v*w < 0 or s*r < 0)
    nf = (s >= 0 and t < 0) + (r >= 0 and p < 0)
    falls = (t < 0) + (p < 0)
    obs = (s > 0 and v < 0) + (r > 0 and w < 0)
    new = (v < 0 and t > 0 and s <= 0) + (w < 0 and p > 0 and r <= 0)
    res = (v < 0 and t > 0) + (w < 0 and p > 0)
    ties = (v < 0 and s > 0 and t == 0) + (w < 0 and r > 0 and p == 0)
    rev = (v < 0 and s > 0 and t < 0) + (w < 0 and r > 0 and p < 0)
    # If u changes, require a change in v of the same sign, only for linked sensitivity.
    dec = (u != 0 and u*v <= 0) or (z != 0 and z*w <= 0)
    # Eliminate cancellation of recorded events by reversal for pure sensitivity.
    flag = (NEW*bool(nf) + FALL*bool(falls) + OFF*off + DECOUPLED*dec +
            NEW_EVENT*bool(new) + MIXED*bool(rev))
    both_flat = rise and t == p == 0
    aligned = (s <= 0 or v < 0) and (r <= 0 or w < 0)
    strict = both_flat and aligned and min(s, r) >= 0
    reciprocal = both_flat and aligned and (s >= 0 or v > 0) and (r >= 0 or w > 0)
    # Summed tie and reversal are deliberately weaker, separate endpoints.
    credit = (int(strict), int(reciprocal), int(rise and t+p == 0),
              int(rise and t+p < 0), ties, res, obs, new, rev)
    inc = (int(y[4] > 0)+int(y[5] > 0), y[4]+y[5], nf, falls, obs,
           new, res, ties, rev, int(off))
    return flag, credit, inc


RULES = ('strict', 'reciprocal', 'total_tie', 'total_reversal', 'ties',
         'residual', 'observed', 'new_events', 'reversals')


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def retain(table, key, cost, history):
    if key not in table or cost < table[key][0]:
        table[key] = (cost, history)


def start(x):
    return (int(x[4] > 0)+int(x[5] > 0), x[4]+x[5]) + (0,)*8


@lru_cache(None)
def one(sequence, q):
    """Smallest cost lexicographically for each attainable number of target events.

    At the end of each week only the current vertex and accumulated number
    of events are needed. Remaining costs add independently of the prefix.
    Discard higher-cost prefixes *only* within these equivalence classes.
    """
    block, index = FORBID[q.case], RULES.index(q.rule)
    dp = {x: {0: (start(x), (x,))} for x in options(q, *sequence[0], len(sequence)==1)}
    for i, visit in enumerate(sequence[1:], 1):
        new = {}
        for y in options(q, *visit, i == len(sequence)-1):
            tab = {}
            for x, old in dp.items():
                flag, credit, inc = edge(x, y)
                if flag & block:
                    continue
                delta = credit[index]
                for n, (cost, path) in old.items():
                    key = n+delta
                    if key in tab and cost[0]+inc[0] > tab[key][0][0]:
                        continue
                    total = add(cost, inc)
                    if key not in tab or total < tab[key][0]:
                        tab[key] = (total, path+(y,))
            if tab:
                new[y] = tab
        dp = new
    out = {}
    for tab in dp.values():
        for n, (cost, path) in tab.items():
            retain(out, n, cost, path)
    return out


def spectrum(q, reading=4, mice=MICE):
    """Join mouse-specific feasible spectra after checking the terminal constraint."""
    if q.reported and not eligible(reading):
        return {}
    a = {0: ((0,)*10, ())}
    for m in mice:
        b = {}
        for j, (c, h) in one(record(m, reading), q).items():
            for k, (d, g) in a.items():
                retain(b, j+k, add(c, d), g+((m, h),))
        a = b
    return {n: (Score(*c), h) for n, (c, h) in a.items()}


def csvtext(items):
    import io
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=list(items[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(items)
    return f.getvalue()


def check_or_write(outputs, write=False):
    for file, body in outputs.items():
        p = BASE / file
        if write:
            p.write_text(body, encoding='utf8', newline='\n')
        elif body != p.read_text(encoding='utf8'):
            raise ValueError('Reproduction mismatch: ' + str(p))
        print(('Wrote ' if write else 'Verified ') + file)
