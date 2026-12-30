"""One omitted mouse in Shayan Figure 4B. Keep the original dark means."""
import argparse
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean

from omit import AXIS, load, need

Q = F(1, 20)  # µV, half a printed decimal
PAIRS = tuple(combinations(range(10), 2))

def objective(line, k, x):
    a, b, c = line
    return a + b*k + c*x


def dark(data, w, drop, e, reader, pair):
    bars, printed, alt = data
    t, b, high, low = map(F, AXIS[w, 'D'])
    # The voltage corresponding to row y is x - k*y. All constraints
    # on the intercept x here have the form x >= or <= a + b*k.
    lower = [(high, t-e), (low, b-e)]
    upper = [(high, t+e), (low, b+e)]
    switches, terms, subsets = [], [], []
    for arm, s in [('A', 1), ('B', -1)]:
        p = printed[w, arm]
        dots = bars[w, 'D'+arm][0] if reader == 1 else alt[w, arm]
        lower.append((p-Q, mean(dots)-e))
        upper.append((p+Q, mean(dots)+e))
        keep, remove = dots, ()
        if arm == drop:
            keep = tuple(v for i,v in enumerate(dots) if i not in pair)
            remove = tuple(dots[i] for i in pair)
        # Lower bounds on the signed retained voltage (-Reg, +Vit).
        chart = (0, s*mean(keep)-e, -s)
        anchor = (-s*p-Q, 0, 0)
        if remove:
            anchor = (5*(-s*p-Q)/4, (-s*mean(remove)-e)/4, F(s, 4))
        a, u, v = [i-j for i, j in zip(chart, anchor)]
        switches.append((-a/v, -u/v))
        terms.append((chart, anchor))
        subsets.append((s, p, keep, remove))
    points = []
    for (a,u), (c,v) in combinations(lower+upper+switches, 2):
        if u == v:
            continue
        k = F(a-c, v-u)
        x = a + u*k
        if k > 0 and max(i+j*k for i,j in lower) <= x <= min(i+j*k for i,j in upper):
            scores = [max(objective(line,k,x) for line in pair) for pair in terms]
            points.append((sum(scores), k, x, scores))
    need(points, 'No axis satisfies both complete means')
    best, k, x, scores = min(points)
    need(abs((x-high)/k-t) <= e and abs((x-low)/k-b) <= e, 'Ticks')
    # Recover a feasible dot shift in each retained or removed subset.
    for (s,p,keep,remove), score in zip(subsets, scores):
        retained = -s*score
        def shifted(dots, target):
            move = (x-target)/k - mean(dots)
            need(abs(move) <= e, 'Dark marker radius')
            return [x-k*(y+move) for y in dots]
        found = shifted(keep, retained)
        need(mean(found) == retained, 'Dark retained mean')
        if remove:
            omitted = max(x-k*(mean(remove)+e), 5*(p-Q)-4*retained)
            found += shifted(remove, omitted)
        need(len(found) == 10 and abs(mean(found)-p) <= Q, 'Original dark mean')
    return best


def light(data, w, drop, e, pair):
    bars, _, _ = data
    t, b, high, low = map(F, AXIS[w, 'L'])
    gap = 0
    for arm, s in [('A', 1), ('B', -1)]:
        dots = bars[w, 'L'+arm][0]
        if arm == drop:
            dots = tuple(v for i,v in enumerate(dots) if i not in pair)
        gap += s*mean(y + s*e for y in dots)
    return max(gap*(high-low)/(b-t+d) for d in (-2*e, 2*e))


def check(root):
    data = load(root)
    expected = {(8,2):(3822,2757), (8,4):(3182,2106),
                (12,2):(1764,3001), (12,4):(1240,2478)}
    for (w,e), hundredths in expected.items():
        for arm, target in zip('AB', hundredths):
            d = min(dark(data,w,arm,e,i,pair) for i in (1,2) for pair in PAIRS)
            light_max = max(light(data,w,arm,e,pair) for pair in PAIRS)
            result = d - light_max
            need((result*100)//1 == target, 'Lower limit rounded down')
            print(w, e, arm, str(result), 'µV', round(float(result),6))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[3])
    check(cli.parse_args().root)
