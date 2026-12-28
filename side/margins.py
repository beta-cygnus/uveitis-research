"""Finite checks that condition on side frequencies, without pooling panels."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import comb


def allocations(n, r, l):
    """Distinct label strings with r right, l left, rest tied."""
    return comb(n, r) * comb(n-r, l)


def one_group(pairs):
    """Number of histology assignments at each net signed agreement."""
    n = len(pairs)
    x = Counter(a for a, _ in pairs)
    y = Counter(b for _, b in pairs)
    right, left = y[1], y[-1]
    r, l, t = x[1], x[-1], x[0]
    histogram = Counter()
    # Each row of the contingency table assigns histology R, L or tie labels
    # within one clinical category. The tie row is fixed by the other two.
    for rr, rl in product(range(min(r, right)+1), range(min(r, left)+1)):
        if rr + rl > r:
            continue
        for lr, ll in product(range(min(l, right-rr)+1), range(min(l, left-rl)+1)):
            tr, tl = right-rr-lr, left-rl-ll
            if lr + ll <= l and tr + tl <= t:
                ways = allocations(r, rr, rl) * allocations(l, lr, ll) * allocations(t, tr, tl)
                histogram[rr+ll-rl-lr] += ways
    if sum(histogram.values()) != allocations(n, right, left):
        raise ArithmeticError("Wrong number of assignments")
    return histogram


def distribution(groups):
    state = Counter({0: 1})
    for group in groups:
        updated = Counter()
        for net, n in one_group(group).items():
            for old, m in state.items():
                updated[net+old] += n*m
        state = updated
    return state


def overlap(groups):
    """Ignoring direction, count assignments of asymmetric status over all complete mice."""
    state = Counter({0: 1})
    for group in groups:
        n = len(group)
        x = sum(a != 0 for a, _ in group)
        y = sum(b != 0 for _, b in group)
        updated = Counter()
        for k in range(max(0, y-(n-x)), min(x, y)+1):
            for old, ways in state.items():
                updated[old+k] += ways * comb(x, k) * comb(n-x, y-k)
        state = updated
    return state


def references(panel, label, rows, blocks):
    def sign(r, l):
        return int(r > l) - int(r < l)
    observed = [(blocks[i-1], sign(a, b), sign(x, y))
                for i, (a, b, x, y) in rows if None not in (a, b, x, y)]
    net = sum(x*y for _, x, y in observed)
    for subset in ("complete", "informative"):
        for hold in ("panel", "within_group"):
            groups = defaultdict(list)
            for group, x, y in observed:
                if subset == "complete" or x*y:
                    groups[group if hold == "within_group" else 0].append((x, y))
            histogram = distribution(groups.values())
            total = sum(histogram.values())
            count = sum(n for k, n in histogram.items() if k >= net)
            nrows = sum(map(len, groups.values()))
            shared = sum(bool(a*b) for _, a, b in observed)
            together = overlap(groups.values())
            reached = sum(n for k, n in together.items() if k >= shared)
            if not histogram[net]:
                raise ArithmeticError("Observed assignment absent")
            yield dict(panel=panel, comparison=label, subset=subset, margins=hold, rows=nrows,
                       observed=net, minimum=min(histogram), maximum=max(histogram),
                       mean=Fraction(sum(k*n for k, n in histogram.items()), total),
                       assignments=total, at_least=count,
                       fraction=Fraction(count, total) if nrows else "",
                       both_asymmetric=shared, overlap_min=min(together), overlap_max=max(together),
                       overlap_fraction=Fraction(reached, sum(together.values())) if subset == "complete" else "",
                       net_frequency=" ".join(f"{k}:{histogram[k]}" for k in sorted(histogram)))
