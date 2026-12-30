"""Independent simultaneous-reading test, using rational upper bounds on chart scores."""
import argparse
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import isqrt, lcm
from pathlib import Path
from audit import G, LABELS, PAPER, default_root, require, sources


def pairings(xs):
    if not xs:
        yield ()
        return
    for j in range(1, len(xs)):
        for rest in pairings(xs[1:j]+xs[j+1:]):
            yield (xs[0]+xs[j],) + rest


def integer(x):
    require(int(x) == x, "Unexpected fractional chart coordinate")
    return int(x)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def support(groups, cap2, n, lo, hi, divisor):
    return weighted(groups, cap2, (lo,)*(5-n) + (hi,)*n, divisor)


def weighted(groups, cap2, w, divisor):
    # x is in half pixels. Relax each bilateral average to a box of radius 8.
    # For any centered z and N >= sqrt(20 sum(z^2)), Cauchy gives
    #   (N + 5 z) . x <= 5 N cap2
    # since mean(x) + sem(x) <= cap2. For any multiple t >= 0, an upper
    # bound on w.x is t*5*N*cap2 + max_box (w - t*(N+5*z)).x .
    # Search for useful rational t, z. Failure to optimize can only loosen it.
    radius = 8
    extra = radius * sum(map(abs, w))
    best = None
    def crude(mid):
        return dot(w, mid)+extra
    for mid in sorted(groups, key=crude, reverse=True):
        ub = Q(crude(mid))
        if best is not None and ub <= best:
            break
        # Trial ordinates affect tightness only. All support bounds are exact.
        ref = [y + (radius if c >= 0 else -radius) for y, c in zip(mid, w)]
        scale = 10**7
        v = [x*scale for x in ref]
        for iteration in range(16):
            z = [5*x-sum(v) for x in v]
            N = 1+isqrt(20*dot(z, z))
            b = [N+5*x for x in z]
            rhs = 5*N*cap2
            if dot(b, ref) <= rhs:
                break
            options = []
            for j in range(5):
                if w[j]*b[j] <= 0:
                    continue
                num, den = abs(w[j]), abs(b[j])
                residual = [c*den-a*num for c, a in zip(w, b)]
                bound = Q(rhs*num+dot(residual, mid)+radius*sum(map(abs, residual)), den)
                options.append((bound, j, residual))
            if not options:
                break
            value, j, residual = min(options)
            ub = min(ub, value)
            if best is not None and ub <= best:
                break
            x = [m + (radius if c > 0 else -radius) for m, c in zip(mid, residual)]
            nxt = [y*scale for y in x]
            nxt[j] += (rhs-dot(b, x))*scale//b[j]
            nxt[j] = max((mid[j]-radius)*scale, min(nxt[j], (mid[j]+radius)*scale))
            v = [(a+2*c)//3 for a, c in zip(v, nxt)]
        best = ub if best is None else max(best, ub)
    return best/(2*divisor)


def geometry(data):
    marks, bars, _ = data
    @lru_cache(None)
    def orientation(week, wave, g):
        key = week, wave, "A" if g == 0 else "B"
        mk, bar = marks[key], bars[key]
        sign = (1 if g == 0 else -1) * (1 if wave == "a" else -1)
        # For each dot both boxes imply the smaller upper endpoint in the
        # oriented coordinate. Retaining width eight only enlarges the set.
        labels = ["y"+str(i) for i in range(1, 11)]
        raw = [integer(min(sign*Q(t[k]) for t in (mk, bar))) for k in labels]
        cap2 = integer(2*(sign*Q(bar["bottom" if sign > 0 else "top"])+4))
        sets = list(pairings(raw))
        require(len(sets) == 945, "Bilateral matchings")
        return [tuple(sorted(x)) for x in sets], cap2

    @lru_cache(None)
    def value(week, wave, g, n, multiplier=0):
        args = ((400, 529, 2300) if wave == "a" else
                (multiplier-2*n, multiplier+10-2*n, 50))
        return support(*orientation(week, wave, g), n, *args)

    def scale(week, wave):
        x = marks[week, wave, "A"]
        y = marks[week, wave, "B"]
        require(all(x[k] == y[k] for k in ("top_y", "bottom_y")), "Shared tick rows")
        return Q(x["top_y"]), Q(x["bottom_y"])

    def hbar(n):
        return (n*G+(5-n)/G)/5

    def lower_a(week, i, j):
        top, bot = scale(week, "a")
        hi, lo = LABELS[week, "a"]
        h = hbar(i)-hbar(j)
        y = value(week, "a", 0, i)+value(week, "a", 1, j)
        # For each shared axis, this is decreasing in y.
        return min((h*(hi*(bot+b)-lo*(top+t))-(hi-lo)*y)/(bot+b-top-t)
                   for t, b in product((-4, 4), repeat=2))

    def upper_b(i, j):
        top, bot = scale(8, "b")
        candidates = []
        for k in (0, 2, 4):
            tail = value(8, "b", 0, i, k)+value(8, "b", 1, j, k)
            center = (G-1/G)*Q(k, 10)
            r, v = hbar(i)-center, hbar(j)-center
            require(min(r, v) >= 0, "Printed-mean direction")
            published = r*(PAPER[8, "R"]+Q(1, 20))-v*(PAPER[8, "V"]-Q(1, 20))
            candidates.append(published+(G-1/G)*500*tail/(bot-top+(-8 if tail >= 0 else 8)))
        return min(candidates)

    return {(i, j): (lower_a(12, i, j)-20*(hbar(i)+hbar(j)),
                     lower_a(8, i, j)-upper_b(i, j)) for i, j in product(range(6), repeat=2)}


def filter_rosters(controls, chart, lam, prev):
    # Exact integer costs. The same mouse cannot be chosen in both arms.
    units = {k: (a-lam*(b-a))/5 for k, (a, b) in controls.items()}
    constants = {k:a+lam*p for k, (a, p) in chart.items()}
    coeff = {(k, h): (h-1)*v for k, v in units.items() for h in (1/G, G)}
    factor = lcm(*(x.denominator for x in [*constants.values(), *coeff.values()]))
    cost = {k:integer(x*factor) for k, x in constants.items()}
    terms = {k:integer(x*factor) for k, x in coeff.items()}
    def arm(keys, sign):
        # For each count of high reciprocals, independently minimize over all
        # subsets of the five mice. No identity ordering inferred from dots.
        options = [[] for _ in range(6)]
        for h in product((1/G, G), repeat=5):
            v = sign*sum(terms[k, x] for k, x in zip(keys, h))
            options[h.count(G)].append(v)
        return tuple(min(v) for v in options)
    if prev is None:
        arms = list(combinations(sorted(controls), 5))
        left = {r:arm(r, 1) for r in arms}
        # Reversing the sign exchanges minimum with maximum. Compute
        # maxima with a separate endpoint enumeration.
        right = {v:arm(v, -1) for v in arms}
        candidates = ((r, v) for r in arms for v in combinations(sorted(controls.keys()-set(r)), 5))
    else:
        left = {r:arm(r, 1) for r in set(r for r, _ in prev)}
        right = {v:arm(v, -1) for v in set(v for _, v in prev)}
        candidates = iter(prev)
    # Once R is fixed, minimize jointly over its six possible endpoint
    # counts and chart cost conditional only on V's count.
    lower = {r:tuple(min(values[i]+cost[i, j] for i in range(6))
                     for j in range(6)) for r, values in left.items()}
    allowed, tested, smallest = [], 0, None
    for r, v in candidates:
        tested += 1
        x, y = lower[r], right[v]
        score = min(x[0]+y[0], x[1]+y[1], x[2]+y[2], x[3]+y[3], x[4]+y[4], x[5]+y[5])
        if score <= 0:
            allowed.append((r, v))
        elif smallest is None or score < smallest:
            smallest = score
    return allowed, tested, Q(smallest, factor)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=default_root())
    data = sources(p.parse_args().root)
    chart = geometry(data)
    print("lambda tested still_possible smallest_excluding_margin_uV")
    remaining = None
    for slope in ("1.45", "1.23", "1.30"):
        remaining, tested, gap = filter_rosters(data[2], chart, Q(slope), remaining)
        if slope == "1.45":
            require(tested == 2018016, "Incomplete Mdx assignment enumeration")
        print(slope, tested, len(remaining), f"{float(gap):.9f}")
    require(not remaining, "Unresolved assignments")


if __name__ == "__main__":
    main()
