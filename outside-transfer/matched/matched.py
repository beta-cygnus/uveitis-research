"""Separate uniform-mouse draws and finite adversarial checks. No downloads."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from functools import lru_cache
from math import comb, perm
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
HEADER = ("archive selection mice blocks dark_R dark_B dark_L light_R light_B light_L "
          "dark_gap_pp light_gap_pp dark_minus_light_pp").split()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def load(root):
    raw = read(root / "control/mice.csv")
    require(len(raw) == len({r["mouse"] for r in raw}) == 5321, "JAX frame")
    jax = []
    for r in raw:
        if r["role"] != "held":
            continue
        pair = []
        for mode in ("dark", "light"):
            a, b = (r[f"{mode}_{side}"] for side in "RL")
            require(all(F(x) > 0 for x in (a, b) if x), "Nonpositive measurement")
            pair.append(F(a) / F(b) if a and b else None)
        jax.append((r["day"], r["group"], *pair))
    paris = [(r["control_panel"], "control", F(r["dark_0.3"]), F(r["light_0.3"]))
             for r in read(root / "outside/ratios.csv") if r["control_panel"] != "Mdx52"]
    require(len(paris) == 60 and all(min(r[2:]) > 0 for r in paris), "Paris frame")
    require(Counter((bool(r[2]), bool(r[3])) for r in jax) ==
            {(True, True): 4035, (False, True): 543, (True, False): 13, (False, False): 4},
            "JAX availability changed")
    return {"JAX": jax, "Paris": paris}


def counts(rows, i):
    v = [r[i] for r in rows if r[i] is not None]
    return len(v), sum(x * 5 <= 4 for x in v), sum(x * 4 >= 5 for x in v)


@lru_cache(None)
def chances(n, r, l):
    """Exact binomial moment inversion of Pr(hits >= 3) in six labelled positions."""
    require(n >= 6 and 0 <= r <= n - l and l >= 0, "Incorrect support")

    def prob(k):
        result = F()
        for j in range(3, 7):
            ways = sum(comb(k, a) * comb(6-k, j-a) * perm(r, a) * perm(l, j-a)
                       for a in range(j + 1))
            result += F((-1)**(j-3) * comb(j-1, 2) * ways, perm(n, j))
        return result

    return tuple(prob(k) for k in (6, 3, 0))


def metrics(rows):
    require(all(r[2] and r[3] for r in rows), "Incomplete record")
    d = chances(*counts(rows, 2))
    l = chances(*counts(rows, 3))
    gd, gl = 100 * (d[0] - d[2]), 100 * (l[0] - l[2])
    return (*d, *l, gd, gl, gd - gl)


def missing(rows):
    """Extremes over all unmeasured pairs within the frame."""
    bounds = []
    for i in (2, 3):
        m, r, l = counts(rows, i)
        n = len(rows)
        a, b = chances(n, r, l+n-m), chances(n, r+n-m, l)
        bounds.append((100 * (a[0] - a[2]), 100 * (b[0] - b[2])))
    (dl, du), (ll, lu) = bounds
    return dl, du, ll, lu, dl-lu, du-ll


def weighted(vectors, weights):
    return tuple(sum(x * w for x, w in zip(col, weights)) / sum(weights)
                 for col in zip(*vectors))


def tilt(values):
    pos = sum((x for x in values if x > 0), F())
    neg = -sum((x for x in values if x < 0), F())
    return max(pos, neg) / min(pos, neg) if pos and neg else None


def small(x):
    return min(x, 1 / x)


def run(root):
    raw = load(root)
    complete = {name: [r for r in sample if all(r[2:])] for name, sample in raw.items()}
    floor = max(min(small(r[i]) for r in sample)
                for sample in complete.values() for i in (2, 3))
    table, diagnostics = [], {}
    for name, sample in complete.items():
        def add(label, rows, values=None):
            out = metrics(rows) if values is None else values
            table.append([name, label, str(len(rows)), str(len({r[0] for r in rows})),
                          *(f"{float(x):.10f}" for x in out)])

        add("uniform_mice", sample)
        if name == "JAX":
            add("labelled_control", [r for r in sample if r[1] == "control"])
        add("trim_tail", [r for r in sample if min(map(small, r[2:])) >= floor])
        blocks = defaultdict(list)
        for r in sample:
            blocks[r[0]].append(r)
        supported = [b for b in blocks.values() if len(b) >= 6]
        eligible = [r for b in supported for r in b]
        by_block = [metrics(b) for b in supported]
        add("eligible_mice", eligible)
        add("block_first", eligible, weighted(by_block, [1] * len(supported)))
        add("same_block_conditional", eligible,
            weighted(by_block, [comb(len(b), 6) for b in supported]))
        ds = [m[-1] for m in by_block]
        diagnostics[name] = (*missing(raw[name]), tilt(ds), sum(x > 0 for x in ds),
                             sum(x < 0 for x in ds), sum(x == 0 for x in ds))
    return [HEADER] + table, floor, diagnostics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    table, floor, diag = run(args.root)
    with (HERE / "matched.csv").open(encoding="utf8", newline="") as src:
        require(list(csv.reader(src)) == table, "Stored summary differs")
    print(f"PASS {len(table)-1} matched-weight comparisons. Support floor {float(floor):.8f}")
    for label, stats in diag.items():
        print(label, "missing bounds dark, light, difference (pp), weight ratio, blocks +/-/0")
        print(*(f"{float(v):.6f}" if isinstance(v, F) else v for v in stats))
