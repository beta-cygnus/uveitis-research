"""Anonymous one-grade stress on the numerators AND denominators of bilateral comparisons."""
import argparse
from fractions import Fraction
from itertools import product, pairwise
from collections import defaultdict
from input import load, check
from limits import SCORES, save, pairs

# Label, V threshold, cap on hypothetical S, require direction of change, omit disputed edges.
SUBMODELS = (
    ("base", 2, 4, False, False), ("low", 1, 4, False, False),
    ("high", 3, 4, False, False), ("highest", 4, 4, False, False),
    ("linked", 2, 4, True, False), ("latent3", 2, 3, False, False),
    ("caption", 2, 4, False, True),
)
BUDGETS = (0, 1, 2, 3, 6, 9, 144)
ZERO = (0, 0, 0)


def observed(v):
    # Tuple fields are V_A, S_A, V_B, S_B. Terminal 3s in M1–M5 exhaust all six.
    for x in pairs(v, "vitreous", 3):
        if v.mouse == "M6" and v.week == 12 and 3 in (x[1], x[3]):
            continue
        yield x


def options(v, threshold, maximum, linked):
    # Keep V and offsets when they constrain adjacent transitions. All other
    # observed S allocations are nuisance variables and may be projected out.
    states = set()
    for a, s, b, t in observed(v):
        for u in range(1+int(a >= threshold and s < maximum)):
            for w in range(1+int(b >= threshold and t < maximum)):
                states.add((u+w, a, b, u, w) if linked else (u+w,))
    return sorted(states)


def compatible(x, y):
    return len(x) == 1 or all(x[i+2] == y[i+2] or
                               (x[i+2]-y[i+2])*(x[i]-y[i]) > 0 for i in (1, 2))


def shifts(a, b, name, k, omit=False):
    """Map correction difference U(start)-U(end) to D, N and N retained from original."""
    bonus = a.scores()[name]-b.scores()[name]
    rise = b.structure-a.structure
    present = bonus >= k and rise >= k
    values = {}
    for delta in range(-2, 3):
        fall = bonus + (delta if name == "total" else 0) >= k
        joint = fall and rise - delta >= k
        values[delta] = ZERO if omit else (int(fall), int(joint), int(joint and present))
    return values


def addto(out, prev, counts, cost):
    x, y, z = counts
    for (d, n, r), c in prev.items():
        key = d+x, n+y, r+z
        if c+cost < out.get(key, 10**6):
            out[key] = c+cost


def possibilities(t, label, threshold, maximum, linked, omitted):
    nodes = [options(v, threshold, maximum, linked) for v in t]
    edges = []
    for x, y in pairwise(nodes):
        edges.append({b: [a for a in x if compatible(a, b)] for b in y})
    return nodes, edges


def series(t, setup, name, k, omitted):
    nodes, edges = setup
    best = {x: {ZERO: x[0]} for x in nodes[0]}
    for (a, b), arrivals in zip(pairwise(t), edges, strict=True):
        skip = omitted and a.mouse == "M6" and 4 <= a.week <= 6
        shift = shifts(a, b, name, k, skip)
        curr = {}
        for y, previous in arrivals.items():
            out = {}
            for x in previous:
                addto(out, best[x], shift[x[0]-y[0]], y[0])
            curr[y] = out
        best = curr
    output = {}
    for counts in best.values():
        addto(output, counts, ZERO, 0)
    return output


def combine_all(paths):
    full = {ZERO: 0}
    for path in paths:
        new = {}
        for point, cost in path.items():
            addto(new, full, point, cost)
        full = new
    return full


def summarise(support, cap):
    original, = [k for k, v in support.items() if v == 0]
    d0, n0, _ = original
    valid = [k for k, v in support.items() if v <= cap]
    ratios = [(Fraction(n, d), n, d) for d, n, _ in valid if d]
    check(ratios, "No positive D")
    small = min(ratios, key=lambda x: (x[0], -x[2]))
    large = max(ratios)
    return dict(budget=cap, original_N=n0, original_D=d0,
                min_D=min(d for d, n, r in valid), max_D=max(d for d, n, r in valid),
                min_N=min(n for d, n, r in valid), max_N=max(n for d, n, r in valid),
                min_ratio_N=small[1], min_ratio_D=small[2], max_ratio_N=large[1], max_ratio_D=large[2],
                max_new=max(n-r for d, n, r in valid), max_lost=n0-min(r for d, n, r in valid),
                min_edits_to_zero=min((cost for (d, n, r), cost in support.items()
                                       if n == 0 and d > 0 and cost <= cap), default=""))


def strict_earlier(a, b, threshold):
    """Can both S values be flat after one extra earlier category per affected eye?"""
    for x, y in product(observed(a), observed(b)):
        step = [y[j+1]-x[j+1] for j in (0, 2)]
        if all(u == 0 or (u == 1 and x[j] >= threshold and x[j] > y[j])
               for j, u in zip((0, 2), step)):
            return sum(step)
    return None


def individual(data):
    rows, changes = [], []
    for t in data:
        for a, b in pairwise(t):
            flags = [key for key in SCORES if a.scores()[key] > b.scores()[key]
                     and b.structure > a.structure]
            if flags:
                edits = strict_earlier(a, b, 2)
                rows.append(dict(mouse=a.mouse, start=a.week, end=b.week, scores="|".join(flags),
                                 total_delta=b.scores()["total"]-a.scores()["total"],
                                 structural_delta=b.structure-a.structure,
                                 earlier_edits=edits, corrected_total_delta=(
                                     b.scores()["total"]-a.scores()["total"]-edits
                                     if edits is not None else ""),
                                 possible_v3=int(strict_earlier(a, b, 3) is not None),
                                 possible_v4=int(strict_earlier(a, b, 4) is not None)))
        for v in t:
            if (1,) not in options(v, 2, 4, False):
                continue
            for key in SCORES:
                for k in (1, 2):
                    diff = []
                    for a, b in pairwise(t):
                        if v.week not in (a.week, b.week):
                            continue
                        delta = 1 if a.week == v.week else -1
                        lookup = shifts(a, b, key, k)
                        d0, n0, _ = lookup[0]
                        d1, n1, _ = lookup[delta]
                        if (d0, n0) != (d1, n1):
                            diff.append((a.week, d1-d0, n1-n0))
                    if diff:
                        changes.append(dict(mouse=v.mouse, corrected_week=v.week, score=key, k=k,
                                            starts="|".join(str(x[0]) for x in diff),
                                            change_D=sum(x[1] for x in diff), change_N=sum(x[2] for x in diff),
                                            created=sum(x[2] == 1 for x in diff),
                                            removed=sum(x[2] == -1 for x in diff)))
    return rows, changes


def run(data):
    earlier, edits = individual(data)
    results = []
    for spec in SUBMODELS:
        label, v, high, linked, omit = spec
        setups = [possibilities(t, *spec) for t in data]
        for name in SCORES:
            for k in (1, 2):
                support = combine_all(series(t, setup, name, k, omit)
                                      for t, setup in zip(data, setups, strict=True))
                base = dict(setting=label, score=name, k=k)
                results.extend(dict(base, **summarise(support, b)) for b in BUDGETS)
    return results, earlier, edits


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    cases, earlier, edits = run(load())
    save("visibility.csv", cases, args.write)
    save("earlier.csv", earlier, args.write)
    save("single.csv", edits, args.write)
    print(len(cases), "coupled score sensitivities and", len(earlier), "local disagreements")
