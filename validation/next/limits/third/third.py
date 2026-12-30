"""Week-10 extensions to the selected anonymous rosters. No data files are changed."""
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import argparse


ORDER = {
    "Mdx": ("-11", "9068257431", "9806157243", "0381625749", "1560794238"),
    "DMDnull": ("1.36", "1459862703", "0127643859", "6184795032", "9435678021"),
}
SCALE = {"a":(150,-100), "b":(300,-300)}


def check(ok, why):
    if not ok:
        raise ArithmeticError(why)


def points(data, j, wave, order, disp):
    key = 10,wave,"AB"[j]
    chart,bar = data[0][key],data[1][key]
    top,bot = F(chart["top_y"]),F(chart["bottom_y"])
    hi,lo = SCALE[wave]
    s = (hi-lo)/(bot-top)
    check(abs(top+hi/s-F(bar["zero"]))<4,"Zero tick")
    raw = sorted(F(chart["y"+str(i)]) for i in range(1,11))
    check(sorted(order)==list("0123456789"),"Ten dots")
    shift = (1-2*j)*disp if wave=="a" else F(0)
    y = [raw[int(i)]+shift for i in order]
    check(top<min(y) and max(y)<bot,"Chart bounds")
    mid = (F(bar["bottom"])+F(bar["top"]))/2
    half = (F(bar["bottom"])-F(bar["top"]))/2
    sem2 = sum(((y[i]+y[i+1])/2-mean(y))**2 for i in range(0,10,2))/20
    tol = 4-abs(mean(y)-mid)
    check(half>tol>0 and (half-tol)**2 < sem2 < (half+tol)**2,"SEM caps")
    return [hi-(p-top)*s for p in y],float(abs(mean(y)-mid))+abs(float(half)-float(sem2)**.5)


def visit10(dots,data,groups,case,disp):
    panel,G,_,limit = case
    goal,*slots = ORDER[panel]
    L,H = 1/G+F("0.0005"), G-F("0.0005")
    peak = F(goal)
    caps,changes,arms = [],[],[]
    for j,group in enumerate(groups):
        da,cap1 = points(data,j,"a",slots[2*j],disp)
        db,cap2 = points(data,j,"b",slots[2*j+1],disp)
        caps.extend((cap1,cap2))
        changes.append((mean(da),mean(db)))
        A = [group[i//2][0]+da[i] for i in range(10)]
        P = [group[i//2][1]+db[i]-da[i] for i in range(10)]
        check(min(A+P)>0,"Positive signals")
        a0,p0 = map(mean,zip(*group))
        order = sorted(range(0,10,2),key=lambda i: sum(A[i:i+2])/sum(P[i:i+2]))
        # For a fixed P change, vary a by reversing the order in which
        # reciprocal gains are raised. Each mouse retains one gain.
        def extreme(keys):
            target = 10*(peak+p0)-L*sum(P)
            ratios = [L]*10
            for i in keys:
                p = sum(P[i:i+2])
                dh = min(H-L,target/p)
                check(dh>=0,"Peak lower bound")
                ratios[i] = ratios[i+1] = L+dh
                target -= dh*p
            check(target==0,"Peak upper bound")
            return mean(a*r for a,r in zip(A,ratios))-a0,ratios
        arms.append((A,P,extreme(order),extreme(reversed(order))))
    low = max(arm[2][0] for arm in arms)
    high = min(arm[3][0] for arm in arms)
    if low <= high:
        common_a = (low+high)/2
        gains = []
        for A,P,(lo,a),(hi,b) in arms:
            t = (common_a-lo)/(hi-lo)
            gains.append([(1-t)*x+t*y for x,y in zip(a,b)])
        u = F(0)
    else:
        check(arms[0][2][0]==low and arms[1][3][0]==high,"Offset direction")
        gains = [arms[0][2][1],arms[1][3][1]]
        u = (low-high)/sum(map(mean,gains))
    signals = [[(a,p,h,u*(1-2*j)) for a,p,h in zip(arm[0],arm[1],gains[j])]
               for j,arm in enumerate(arms)]
    result = dots.verify(case,groups,changes,signals)
    check(disp==0 or result[1]==0,"Expected a zero-offset example")
    check(result[0]<limit and result[-1]==peak,"Variation or common peak change")
    return result+(max(caps),)


def main(root):
    import sys
    sys.path.insert(0,str(root/"validation/next/limits/mixedwitness"))
    import dots
    data,controls = dots.load(root)
    for wave in SCALE:
        for k in ("top_y","bottom_y"):
            check(data[0][10,wave,"A"][k]==data[0][10,wave,"B"][k],"Shared ticks")
    print("panel week a_displacement maxTV maxU minGain maxGain minSignal corrected_a corrected_P maxCap_px")
    for case in dots.CASES_DOT:
        panel,G,ranks,_ = case
        groups=[[controls[panel,i] for i in group] for group in ranks]
        check(len(set(ranks[0]+ranks[1]))==10,"Disjoint rosters")
        for week in (8,10,12):
            for disp in ((F(0),F(1)) if week == 10 else (F("3.65"),)):
                out = (visit10(dots,data,groups,case,disp) if week == 10
                       else dots.build(data,groups,case,week))
                print(panel,week,float(disp),*(f"{float(x):.8f}" for x in out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root",type=Path)
    main(parser.parse_args().root or Path(__file__).resolve().parents[4])
