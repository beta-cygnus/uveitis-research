"""Exact hypothetical signals for the +0.3 control panel, using published group inputs."""
import argparse
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import sys


CASES = (
    ("DMDnull", F("1.20"), ((1,2,3,4,5), (6,7,8,11,12)), F("0.05")),
    ("Mdx", F("1.15"), ((3,5,6,7,15), (2,10,11,12,14)), F("0.025")),
)
SMALL = {"Mdx": F("0.126"), "DMDnull": F("0.119")}


def check(condition, label):
    if not condition:
        raise ArithmeticError(label)


def verify(case, rows, chart, signals):
    """Each synthetic signal is (a, P, reciprocal gain, additive trough)."""
    panel, G, ranks, _ = case
    corrected = []
    all_gains, variations, minima, offsets = [], [], [], []
    for group, indices, changes, observations in zip(rows, ranks, chart, signals):
        check(len(group) == len(indices) == 5 and len(observations) == 10, "Roster")
        a0, p0 = zip(*(row for row in group for _ in range(2)))
        a, p, h, u = zip(*observations)
        gains = [1/v for v in h]
        check(all(1/G < g < G for g in gains), "Gain boundary")
        check(all(abs(z) < 20 for z in u), "Trough boundary")
        ca = [v*(x-z) for x, v, z in zip(a, h, u)]
        cp = [v*y for y, v in zip(p, h)]
        minima.append(min(*a0, *p0, *a, *p, *ca, *cp))
        check(minima[-1] > 0, "Nonpositive signal")
        tv = sum(abs(x/sum(a)-y/sum(p)) for x, y in zip(a,p))/2
        check(tv < F("0.181"), "TV boundary")
        check((mean(a)-mean(a0), mean(a)+mean(p)-mean(a0)-mean(p0)) == changes, "Chart")
        corrected.append((mean(ca)-mean(a0), mean(cp)-mean(p0)))
        all_gains.extend(gains)
        offsets.extend(map(abs, u))
        variations.append(tv)
    check(corrected[0] == corrected[1], "Changes must agree in both signals")
    return (max(variations), max(offsets), min(all_gains), max(all_gains),
            min(minima), *corrected[0])


def construct(case, groups, chart, D):
    _, G, _, pv = case
    L, H = 1/G + F("0.001"), G - F("0.001")
    # R has four mice at H and V has one. In each group the other mice use L.
    blocks = (4, 1)
    base = [tuple(map(mean, zip(*group))) for group in groups]
    (ar,pr),(av,pv0) = base
    (A,P),(B,Q) = [(a+r,p+b-r) for (a,p),(r,b) in zip(base,chart)]
    high_p_r = ((Q*(L+(H-L)*pv)-pv0+pr)/P-L)/(H-L)
    high_a_r, high_a_v = high_p_r-D, pv+D
    u = (A*(L+(H-L)*high_a_r)-ar - B*(L+(H-L)*high_a_v)+av)/(H+L)
    signals = []
    for n, a, p, alpha, pi, z in ((blocks[0], A, P, high_a_r, high_p_r, u),
                                    (blocks[1], B, Q, high_a_v, pv, -u)):
        check(0 < alpha < 1 and 0 < pi < 1, "Signal fractions")
        high = (5*a*alpha/n, 5*p*pi/n, H, z)
        low = (5*a*(1-alpha)/(5-n), 5*p*(1-pi)/(5-n), L, z)
        signals.append([high]*(2*n)+[low]*(10-2*n))
    return signals


def load(root):
    sys.path.insert(0, str(root/"validation/next/limits/popreview"))
    from proof import inputs, corners, read
    data = inputs(root)
    controls = {}
    for row in read(root/"validation/next/limits/scales/scales.csv"):
        if row["log_level"] == "0.3" and row["reused"] == "0":
            controls[row["panel"], int(row["rank"])] = F(row["a_uv"]), F(row["p_uv"])
    return data, controls, corners


def roster(case, controls):
    panel, _, ranks, _ = case
    check(len(set(ranks[0]+ranks[1])) == 10, "Disjoint mice")
    return [[controls[panel,i] for i in arm] for arm in ranks]


def main(root):
    data, controls, corners = load(root)
    print("panel week pixels maxTV maxU minGain maxGain minSignal corrected_a_change corrected_P_change")
    for case in CASES:
        groups = roster(case, controls)
        for week in (8,12):
            a, _ = corners(data,week,1,0)
            tick = data[0][week,"a","A"]
            scale = 200/(F(tick["bottom_y"])-F(tick["top_y"]))
            for pixels, D in ((F(0),F("0.18")), (F("3.8"),SMALL[case[0]])):
                # Reading 1. Move all a dots down in R and up in V. Keep both ticks.
                changes = (a[0][0]-scale*pixels, a[0][1]+scale*pixels)
                chart = tuple(zip(changes,data[2][week]))
                signals = construct(case, groups, chart, D)
                values = verify(case, groups, chart, signals)
                check(values[0] == D, "TV")
                print(case[0], week, float(pixels), *(f"{float(v):.8f}" for v in values))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path)
    main(parser.parse_args().root or Path(__file__).resolve().parents[4])
