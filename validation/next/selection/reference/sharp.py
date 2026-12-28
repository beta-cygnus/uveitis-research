"""Attainability check for the fixed Shayan reference witness. No eye reconstruction."""
import argparse
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean
import reference as ref


def partitions(labels):
    if not labels:
        yield ()
        return
    for j in range(1, len(labels)):
        for tail in partitions(labels[1:j] + labels[j+1:]):
            yield ((labels[0], labels[j]),) + tail


def admitted(ys, upper, lower):
    # Both caps within one pixel. Compare squared SEM to rational limits.
    mu = mean(ys)
    a, b = mu - F(upper), F(lower) - mu
    lo, hi = max(0, a-1, b-1), min(a+1, b+1)
    return {ps for ps in partitions(tuple(range(1, 11)))
            if hi >= 0 and lo**2 <= sum((ys[i-1]+ys[j-1]-2*mu)**2
                                        for i, j in ps)/80 <= hi**2}


def canonical(ps):
    return tuple(sorted(tuple(sorted(p)) for p in ps))


def layouts(root, values):
    loc = {int(r["id"]): F(r["y_px"]) for r in ref.rows(root, "thickqa/dots.csv")
           if r["bar"] == "12a"}
    sc, = [r for r in ref.rows(root, "thickqa/scale.csv") if r["bar"] == "12a"]
    oct_pairs = admitted([loc[j] for p in ref.THICK for j in p], sc["upper_y"], sc["lower_y"])
    ref.require(len(oct_pairs) == 96 and tuple(zip(range(1,11,2),range(2,11,2))) in oct_pairs,
                "thickness partition")
    print("Admitted of 945 labelled-slot partitions: OCT 96", end="")
    for w, count in ((8,204), (12,113)):
        row, = [r for r in ref.rows(root, "errors/centres.csv")
                if (r["wave"],r["bar"],int(r["week"])) == ("DA_b","A",w)]
        t, b, high = map(F, ref.AXES[w])
        valid = admitted([t + (high-x)*(b-t)/(high+300) for x in values[w]],
                         row["top"], row["bottom"])
        ref.require(len(valid) == count and canonical(ref.ORDERS[w]) in valid, "ERG partition")
        print(f", b week {w} {count}", end="")
    print()
    # Only relabel these valid pairs. A subset of all assignments suffices
    # to attain the universal bounds. Indices count from the highest marker.
    a = ((1,4),(3,8),(5,9),(6,7),(2,10))
    variants = ((ref.ORDERS[8], ref.ORDERS[12]),
                (a, ((8,10),(1,5),(2,6),(3,7),(4,9))),
                (a, ((1,5),(2,6),(3,7),(4,9),(8,10))))
    def side(ps, flip):
        return [j-1 for i,p in enumerate(ps) for j in (p[::-1] if i < flip else p)]
    for x,y in variants:
        ref.require(canonical(x) == canonical(ref.ORDERS[8])
                    and canonical(y) == canonical(ref.ORDERS[12]), "relabel only")
        for u,v in product((0,5),range(5)):
            yield tuple(-max(values[8][i],values[12][j])
                        for i,j in zip(side(x,u),side(y,v)))


def verify(root):
    band = ref.band_flags(root)
    dots = ref.electrical(root)
    values = {w: sorted(dots[w], reverse=True) for w in (8,12)}
    witnesses = list(layouts(root, values))
    losses = sorted(-d for v in values.values() for d in v)
    for target in (0,50):
        def counts(x):
            return x >= target if target else x > 0
        # h is half the allowed gap. A reference offset is fixed over visits.
        # Test every breakpoint and one interior point of every linear-sign cell.
        knots = sorted({abs(x-target) for x in losses if abs(x-target) < 70} | {F(0),F(70)})
        for h in sorted(knots + [(x+y)/2 for x,y in zip(knots,knots[1:])]):
            # Every escape among six eyes consumes a different visit marker.
            low = sum(counts(x-h) for x in losses[:6])
            eyes, mice = set(), set()
            for mins, offsets in product(witnesses, ([0]*10,[-h,h]*4+[0,0],[-h,h]*5)):
                cases = [i for i in range(10) if band[i] and counts(mins[i]+offsets[i])]
                eyes.add(len(cases))
                mice.add(len({i//2 for i in cases}))
            ref.require(eyes == set(range(low,7)), "eye range")
            ref.require(mice == set(range((low+1)//2,6)), "mouse range")
        cuts = [2*(x-target) for x in losses[:6] if counts(x)]
        print(f"threshold {target} uV: lower eye count {len(cuts)} to 0 at gaps",
              *[f"{float(x):.8f}" for x in cuts], "uV")
    # Witnesses at h=70 remain legal for every larger allowed gap.
    print("PASS every marginal count attained, including threshold ties")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    verify(parser.parse_args().root or Path(__file__).resolve().parents[4])
