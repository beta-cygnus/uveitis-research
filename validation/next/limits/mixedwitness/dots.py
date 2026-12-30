"""Verify hypothetical dot assignments, SEM caps and mouse-specific gains exactly."""
import argparse
import csv
from fractions import Fraction as F
from math import sqrt
from pathlib import Path
from statistics import mean

# Each string permutes ten positions in ascending pixel order. Consecutive
# pairs of positions belong to the same hypothetical mouse. No observed key is used.
CASES_DOT = (
    ("DMDnull", F("1.20"), ((1,2,4,6,11), (3,5,7,9,12)), F("0.1198")),
    ("Mdx", F("1.15"), ((3,5,6,7,15), (2,10,11,12,14)), F("0.1268")),
)
SCALES = {("a",8):(100,-100), ("b",8):(200,-300),
          ("a",12):(50,-150), ("b",12):(100,-300)}
# Desired corrected peak change, followed by R a,b and V a,b permutations.
ORDER = {
    ("Mdx",8): ("-21.76","1392684705","7102536489","5031648729","9751364028"),
    ("Mdx",12): ("-19.44","2649307518","9806317425","2076358149","8940357216"),
    ("DMDnull",8): ("-19.46","6845079312","6732051489","4753860912","1245760893"),
    ("DMDnull",12): ("-7.54","7640582913","6497153802","6851924703","1640327859"),
}


def check(condition, label):
    if not condition:
        raise ArithmeticError(label)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def load(root):
    nxt = root/"validation/next"
    marks = {(int(r["week"]),r["wave"],r["bar"]):r for r in read(nxt/"shayan/marks.csv")}
    bars = {(int(r["week"]),r["wave"][-1],r["bar"]):r for r in read(root/"errors/centres.csv")
            if r["wave"].startswith("DA_")}
    means = {(int(r["week"]),r["series"]):F(r["da_b_change_uv"]) for r in read(root/"mouse/means.csv")}
    printed = {w:(means[w,"Reg-2.3"],means[w,"Vit_D-15"]) for w in (8,12)}
    for wave,week in SCALES:
        for key in ("top_y","bottom_y"):
            check(marks[week,wave,"A"][key]==marks[week,wave,"B"][key], "Shared axis")
        check(bars[week,wave,"A"]["zero"]==bars[week,wave,"B"]["zero"], "Shared zero")
    controls = {}
    for r in read(nxt/"limits/scales/scales.csv"):
        if r["log_level"] == "0.3" and r["reused"] == "0":
            key = r["panel"], int(r["rank"])
            check(r["n_complete_eyes"] == "2" and key not in controls, "Bilateral input")
            controls[key] = F(r["a_uv"]), F(r["p_uv"])
            check(sum(controls[key]) == F(r["b_uv"]), "Control peak")
    return (marks,bars,printed), controls


def points(data, week, j, wave, order):
    key = week, wave, "AB"[j]
    row, bar = data[0][key], data[1][key]
    hi, lo = SCALES[wave,week]
    tick = F("-3.5") if wave == "a" else F(0)
    top, bot = (F(row[k])+tick for k in ("top_y","bottom_y"))
    scale = (hi-lo)/(bot-top)
    check(abs(top+hi/scale-F(bar["zero"])) < 4, "Zero tick")
    raw = sorted(F(row["y"+str(i)]) for i in range(1,11))
    shift = (F("3.65")*(1-2*j) if wave == "a" else
             top+(hi-data[2][week][j])/scale-mean(raw))
    check(wave == "a" or abs(shift) < F("0.35"), "Printed b anchor shift")
    check(abs(shift) < 4 and sorted(order)==list("0123456789"), "Dots")
    y = [raw[int(i)]+shift for i in order]
    check(top < min(y) <= max(y) < bot, "Axis")
    mid = (F(bar["top"])+F(bar["bottom"]))/2
    half = (F(bar["bottom"])-F(bar["top"]))/2
    bilateral = [(y[i]+y[i+1])/2 for i in range(0,10,2)]
    sem2 = sum((z-mean(y))**2 for z in bilateral)/20
    tol = 4-abs(mid-mean(y))
    check(half > tol > 0 and (half-tol)**2 < sem2 < (half+tol)**2, "SEM caps")
    cap = float(abs(mid-mean(y)))+abs(float(half)-sqrt(sem2))
    values = [hi-(z-top)*scale for z in y]
    if wave == "b":
        check(mean(values)==data[2][week][j], "Printed b")
    return values, cap


def verify(case, groups, changes, arms):
    _, G, _, _ = case
    gains, minima, offsets, variation, corrected = [], [], [], [], []
    for base, observed, (da,db) in zip(groups,arms,changes):
        check(len(base)==5 and len(observed)==10, "Counts")
        A0,P0 = map(mean,zip(*base))
        a,p,h,u = zip(*observed)
        check(mean(a)-A0==da and mean(a)+mean(p)-A0-P0==db, "Chart changes")
        check(h[::2]==h[1::2], "Gain within mouse")
        gains.extend(1/r for r in h)
        offsets.extend(map(abs,u))
        variation.append(sum(abs(x/sum(a)-y/sum(p)) for x,y in zip(a,p))/2)
        ca = [r*(x-z) for x,r,z in zip(a,h,u)]
        cb = [r*(x+y-z) for x,y,r,z in observed]
        minima.extend(min(x,y,t,b-t) for x,y,t,b in zip(a,p,ca,cb))
        corrected.append((mean(ca)-A0,mean(cb)-A0-P0))
    check(corrected[0]==corrected[1], "Corrected changes in a and b")
    check(1/G < min(gains) <= max(gains) < G and max(offsets)<20, "Recording limits")
    check(min(minima)>0, "Strictly positive final a and P")
    x,b = corrected[0]
    return max(variation), max(offsets), min(gains), max(gains), min(minima), x, b-x


def build(data, groups, case, week):
    panel,G,_,limit = case
    target,*permutations = ORDER[panel,week]
    L, H = 1/G + F("0.0005"), G - F("0.0005")
    caps, arms, changes, pre, avg_h = [], [], [], [], []
    for j, group in enumerate(groups):
        a, e1 = points(data,week,j,"a",permutations[2*j])
        b, e2 = points(data,week,j,"b",permutations[2*j+1])
        caps.extend((e1,e2))
        changes.append((mean(a),mean(b)))
        A = [x+group[i//2][0] for i,x in enumerate(a)]
        P = [y-x+group[i//2][1] for i,(x,y) in enumerate(zip(a,b))]
        check(min(P) > 0, "Positive peaks")
        # Start every mouse at L. Increase gains in the selected order to
        # reach the same corrected peak change. Both eyes get the same h.
        sign = 1-2*j
        remaining = 10*F(target)+2*sum(p for _,p in group)-L*sum(P)
        h = [L]*10
        def priority(i):
            return (sign*sum(A[i:i+2])-2*F("19.95"))/sum(P[i:i+2])
        for i in sorted(range(0,10,2), key=priority):
            total = sum(P[i:i+2])
            extra = min(H-L,remaining/total)
            check(extra >= 0, "Peak target below range")
            h[i] = h[i+1] = L+extra
            remaining -= extra*total
        check(remaining==0, "Peak target above range")
        avg_h.append(mean(h))
        pre.append(mean(x*r for x,r in zip(A,h))-mean(x for x,_ in group))
        arms.append(list(zip(A,P,h)))
    u = (pre[0]-pre[1])/sum(avg_h)
    signals = [[(*row,u*(1-2*j)) for row in arm] for j,arm in enumerate(arms)]
    out = verify(case,groups,changes,signals)
    check(out[0] < limit and out[-1]==F(target), "Variation or peak")
    return (*out,max(caps))


def main(root):
    data,controls = load(root)
    print("panel week maxTV maxU minGain maxGain minSignal corrected_a_change corrected_P_change cap_px")
    for case in CASES_DOT:
        panel,_,ranks,_ = case
        check(len(set(ranks[0]+ranks[1]))==10, "Disjoint mice")
        groups = [[controls[panel,i] for i in arm] for arm in ranks]
        for week in (8,12):
            out = build(data,groups,case,week)
            print(case[0],week,*(f"{float(v):.8f}" for v in out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root",type=Path)
    main(parser.parse_args().root or Path(__file__).resolve().parents[4])
