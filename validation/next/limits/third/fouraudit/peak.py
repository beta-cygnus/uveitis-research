"""Independent disjoint-set and endpoint replay for separate eye gains at week 8."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from itertools import combinations, product
from math import lcm
from pathlib import Path
from statistics import mean
from audit import PAPER, default_root, require, sources, table


def read(root):
    folder = root / "validation/next/limits"
    controls = {(r["panel"], int(r["rank"])):Q(r["b_uv"])-Q(r["a_uv"])
                for r in table(folder / "scales/scales.csv")
                if r["log_level"] == "0.3" and r["reused"] == "0"}
    pairs = {}
    for row in table(folder / "third/differences.csv"):
        k = row["panel"], int(row["rank"])
        center = controls.pop(k)
        delta = sum(s*int(row[q+"_half_difference_centi_uv"])
                    for q, s in (("b", 1), ("a", -1)))
        pairs.setdefault(k[0], []).append([center+Q(s*delta, 100) for s in (-1, 1)])
    require(not controls, "Missing pair")
    return pairs


def split_min(pairs, G):
    # For a fixed arm, the endpoint assignment is determined by order statistics
    # of its ten signed peaks. Minimize over two disjoint five-mouse subsets.
    scale = lcm(*(x.denominator for pair in pairs for x in pair))
    rows = [tuple(int(scale*x) for x in pair) for pair in pairs]
    R, V = [[] for _ in range(11)], [[] for _ in range(11)]
    p, q = G.numerator, G.denominator
    for arm in combinations(range(len(pairs)), 5):
        mask = sum(1 << i for i in arm)
        vals = sorted(x for i in arm for x in rows[i])
        for k in range(11):
            R[k].append((q*sum(vals[:10-k])-p*sum(vals[10-k:]), mask))
            V[k].append((p*sum(vals[:k])-q*sum(vals[k:]), mask))
    for group in R+V:
        group.sort()
    def find(left, right):
        best = None
        for a, mask in left:
            if best is not None and a+right[0][0] >= best:
                break
            for b, other in right:
                if best is not None and a+b >= best:
                    break
                if not mask & other:
                    best = a+b
                    break
        return Q((p-q)*best, p*q*scale*10)
    return {(n, m):find(R[n], V[m]) for n, m in product(range(11), repeat=2)}


def chart(marks, raw, G, e):
    btop, bbot = [Q(marks[8, "b", "A"][k]) for k in ("top_y", "bottom_y")]
    atop, abot = [Q(marks[8, "a", "A"][k]) for k in ("top_y", "bottom_y")]
    sides = {}
    for arm, position, sign in (("R", "A", 1), ("V", "B", -1)):
        def dots(wave):
            return sorted(Q(raw[8, wave, position]["y"+str(i)]) for i in range(1, 11))
        for n in range(11):
            h = sorted(n*[G]+(10-n)*[1/G], reverse=(sign < 0))
            # In the positive R contribution to V minus R, increasing the
            # ordinate decreases the a magnitude. In V use the reverse.
            a = {}
            for i, j in product((-e, e), repeat=2):
                x, y = atop+i, abot+j
                a[i, j] = sign*mean(t*100*(x+y-2*(v+sign*e))/(y-x)
                                    for t, v in zip(h, dots("a")))
            # Solve the separate centered b dot box directly. Optimize each
            # displacement by its own signed coefficient after removing hbar.
            center = mean(h)
            coeff = [sign*(t-center) for t in reversed(h)]
            residual = mean(c*v-abs(c)*e for c, v in zip(coeff, dots("b")))
            require(residual <= 0, "Peak order")
            b = -center*(sign*PAPER[8, arm]+Q(1, 20))+500*residual/(bbot-btop-2*e)
            sides[arm, n] = a, b, 1+center
    out = {}
    for n, m in product(range(11), repeat=2):
        ar, br, er = sides["R", n]
        av, bv, ev = sides["V", m]
        out[n, m] = min(ar[k]+av[k] for k in ar)+br+bv, er+ev
    return out


def main():
    cli = ArgumentParser()
    cli.add_argument("--root", type=Path, default=default_root())
    root = cli.parse_args().root
    G, e = Q(11, 10), Q(4)
    marks, bars, _ = sources(root)
    charts = [chart(marks, source, G, e) for source in (marks, bars)]
    costs = []
    for panel, pairs in read(root).items():
        base = split_min(pairs, G)
        for i, ch in enumerate(charts, 1):
            for key, (chart_part, error) in ch.items():
                # The two within-pair peak rounding errors have opposite
                # signs. Only a pair with unequal eye gains can contribute.
                mixed = sum(min(n, 10-n) for n in key)
                margin = base[key]+chart_part-mixed*(G-1/G)/1000
                costs.append((margin, margin/error, margin-3*error, margin-4*error,
                              panel, i, key))
    for k in range(4):
        row = min(costs, key=lambda x:x[k])
        print(k, f"{float(row[k]):.11f}", *row[4:])
    require(len(costs) == 968, "Case count")
    require(Q("12.63446") < min(x[0] for x in costs) < Q("12.63447"), "Separation")
    require(Q("3.1514529") < min(x[1] for x in costs) < Q("3.1514530"), "Additional peak error")


if __name__ == "__main__":
    main()
