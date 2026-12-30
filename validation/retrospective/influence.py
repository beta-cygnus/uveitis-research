"""Check a single bilateral omission by enumerating the 45 eye pairs in each panel."""
from functools import lru_cache
from itertools import combinations
from adaptation import WEEKS, ARMS, F, mean, need, pixels, slope, interval


@lru_cache(None)
def retained(w, mode, which, reader, drop):
    dots = pixels(w, mode, which, reader)
    if not drop:
        return [mean(dots)]
    # Each candidate pair can be extended to a partition of the remaining eight.
    values = [(sum(dots) - a - b) / 8 for a, b in combinations(dots, 2)]
    need(len(values) == 45, 'Bilateral options')
    return values


def low(w, e, arm, reader):
    c = F(0)
    for mode, sign in (('DA', 1), ('LA', -1)):
        x, y = (retained(w, mode, k, reader, k == arm) for k in ARMS)
        # Extremize changes of the two retained means independently of the
        # marker index. One pair at a time, with shared scale per panel.
        c += min((sign * (a - b) - 2*e) * slope(w, mode, d)
                 for a in x for b in y for d in (-2*e, 2*e))
    return c


def demo():
    target = {8: [51919,16307,5962], 10: [61917,24576,13581], 12: [38516,1606,13534]}
    for w in WEEKS:
        for e in (0, 2, 4):
            floors = [min(low(w, e, omit, j) for j in (1, 2)) for omit in ('', 'A', 'B')]
            need(min(floors) > 0 and floors[0] == interval(w, e, False)[2][0], 'Full / single sign')
            if e == 4:
                need([int(x * 1000) for x in floors] == target[w], 'Bounds at four pixels')
            print(w, e, 'full, one Reg, one Vit', *(round(float(x),6) for x in floors))
    print('PASS both digitizations and all single bilateral omissions')


if __name__ == '__main__':
    demo()
