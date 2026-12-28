"""Exact finite sensitivity of Figure 4B group differences. No subject IDs."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path

# Order: high and low tick values (microvolts). Nominal y increases down-page.
TICKS = {("a",8):(100,-100), ("b",8):(200,-300), ("a",10):(150,-100),
         ("b",10):(300,-300), ("a",12):(50,-150), ("b",12):(100,-300)}
PRINT = {8:(F("-101.3"),F("6.7")), 12:(F("-94.1"),F("-22.3"))}
WEIGHTS = {"full":[1]*10, "nine":[0]+[1]*9,
           "five":[0]+[1]*8+[2], "four":[0,0]+[1]*8}


def check(ok):
    if not ok:
        raise ArithmeticError("Mean verification failed")


def read(file):
    with file.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def source(root):
    current = {(r["wave"],int(r["week"]),r["bar"]):r
               for r in read(root/"validation/next/shayan/marks.csv")}
    earlier = {(r["wave"][-1],int(r["week"]),r["bar"]):r
               for r in read(root/"errors/centres.csv") if r["wave"] in ("DA_a","DA_b")}
    values = {(int(r["week"]),r["series"]):F(r["da_b_change_uv"])
              for r in read(root/"mouse/means.csv")}
    check(all(tuple(values[w,s] for s in ("Reg-2.3","Vit_D-15")) == v
              for w,v in PRINT.items()))
    out = {}
    for wave,w in TICKS:
        def endpoints(bar):
            row = current[wave,w,bar]
            return F(row["top_y"]), F(row["bottom_y"])
        top,bot = endpoints("A")
        check((top,bot) == endpoints("B"))
        for j,table in enumerate((current,earlier),1):
            dots = []
            for bar in "AB":
                row = table[wave,w,bar]
                y = sorted(F(row[f"y{k}"]) for k in range(1,11))
                check(top+8 < y[0] <= y[-1] < bot-8)
                old = earlier[wave,w,bar]
                cap = (F(old["top"])+F(old["bottom"]))/2
                check(abs(sum(y)/10-cap) <= F("0.65"))
                dots.append(y)
            out[wave,w,j] = (TICKS[wave,w],top,bot,dots)
    return out, earlier


def endpoints(panel, r, scheme, printed=None, rounding=F(1,20)):
    """Exact interval for group B minus A on one waveform in this model."""
    (high,low),top,bot,dots = panel
    weights = WEIGHTS[scheme]
    # Sign +1 minimizes the gap, -1 maximizes it. Place high weights at
    # small y in A and large y in B to minimize the gap in voltage.
    extrema = []
    for sign in (1,-1):
        groups = []
        for i,ys in enumerate(dots):
            direction = sign*(1-2*i)
            ws = sorted(weights,reverse=direction>0)
            ds = [v-int(printed is not None) for v in ws]
            moved = [y-direction*r*F(d,abs(d)) if d else y for d,y in zip(ds,ys)]
            correction = sum(d*y for d,y in zip(ds,moved))
            groups.append((ws,ds,moved,correction))
        gap = groups[0][-1]-groups[1][-1]
        # The intercept cancels. Pick the sharper slope only if it helps.
        a = r if sign*gap < 0 else -r
        s = F(high-low,bot-top-2*a)
        origin = high+s*(top+a)
        means = []
        for i,(ws,ds,ys,_) in enumerate(groups):
            if printed is not None:
                goal = printed[i] + sign*(1-2*i)*rounding
                # All original ten readings must average to goal. Only
                # untouched unit-weight markers need absorb the residual.
                delta = (10*(origin-goal)/s - sum(ys))/ds.count(0)
                check(abs(delta) <= r)
                ys = [y if d else y+delta for y,d in zip(ys,ds)]
                check(origin-s*sum(ys)/10 == goal)
            check(all(abs(x-y)<=r for x,y in zip(ys,dots[i])))
            means.append(origin-s*sum(w*y for w,y in zip(ws,ys))/sum(ws))
        extrema.append(means[1]-means[0])
    check(extrema[0]<=extrema[1])
    return tuple(extrema)


def minus(a,b,sign):
    values = [x-sign*y for x,y in product(b,a)]
    return min(values),max(values)


def reversal(data, caps, week, reading):
    """One post hoc four-pixel stress preserving the displayed full-data SEM caps.

    Ranks are local to each column. The two extreme ranks belong to one
    hypothetical mouse; assign the omitted eye to the unfavorable rank. No
    ties or horizontal offsets in the figure are treated as identity labels.
    """
    values = []
    for wave, bar in product("ab", "AB"):
        (high,low),top,bot,series = data[wave,week,reading]
        slope = F(high-low,bot-top-8)
        zero = high+slope*(top+4)
        original = series["AB".index(bar)]
        if wave == "a":
            shift = [4]*10 if bar == "A" else [-4]*10
            shift[0], shift[-1] = -4, 4
            if week == 12 and bar == "B":
                shift[7] = 1
        else:
            goal = PRINT[week]["AB".index(bar)]
            middle = (10*(zero-goal)/slope-sum(original))/8
            spread = 4-abs(middle) if week == 8 and bar == "A" else 0
            shift = [-4]+[middle-spread]*4+[middle+spread]*4+[4]
        y = [v+d for v,d in zip(original,shift)]
        check(len(y)==10 and max(map(abs,shift))<=4)
        mean = sum(y,F(0))/10
        if wave == "b":
            check(zero-slope*mean == goal)
        # SEM of the original five hypothetical mouse averages in pixel units.
        d = [(y[k]+y[l])/2 for k,l in ((0,9),(1,2),(3,4),(5,6),(7,8))]
        var = sum((v-mean)**2 for v in d)/20
        cap = caps[wave,week,bar]
        center = (F(cap["bottom"])+F(cap["top"]))/2
        half = (F(cap["bottom"])-F(cap["top"]))/2
        room = 4-abs(mean-center)
        check(room>=0 and max(0,half-room)**2 <= var <= (half+room)**2)
        d[0] = y[-1] if (wave=="a") == (bar=="A") else y[0]
        values.append(zero-slope*sum(d)/5)
    aA,aB,bA,bB = values
    diff = (bB-bA)-(aB-aA)
    check(diff<0)
    return diff


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path)
    data,caps = source(parser.parse_args().root or Path(__file__).resolve().parents[4])
    fmt = lambda pair: " ".join(f"{float(x):.2f}" for x in pair)
    max_move = F(0)
    print("week reading    b_A    b_B     bGap    aGap     bGap-aGap (microvolts)")
    for w,j in product((8,10,12),(1,2)):
        a,b = data["a",w,j], data["b",w,j]
        (high,low),h,l,dots = b
        s = F(high-low,l-h)
        levels = [high-s*(sum(y)/10-h) for y in dots]
        if w in PRINT:
            for val,p in zip(levels,PRINT[w]):
                max_move = max(max_move,abs(val-p)/s)
        da,db = [endpoints(p,0,"full")[0] for p in (a,b)]
        print(w,j,fmt([*levels,db,da,db-da]))
    check(max_move == F("0.343425"))
    print("Maximum uniform per-bar adjustment for printed b means (px):",float(max_move))
    print("week reading px scheme | chart b-a | anchored b-a | chart b+a | anchored b+a")
    for w,j,r,scheme in product((8,10,12),(1,2),(2,4),WEIGHTS):
        a = endpoints(data["a",w,j],r,scheme)
        b = endpoints(data["b",w,j],r,scheme)
        p = endpoints(data["b",w,j],r,scheme,PRINT[w]) if w in PRINT else b
        d = [minus(a,y,k) for k in (1,-1) for y in (b,p)]
        print(w,j,r,scheme,"|"," | ".join(fmt(z) for z in d))
        if scheme == "full":
            check(all(x>0 for x,_ in d))
        if scheme == "nine":
            check((d[0][0]>0)==(w!=10))
        if scheme == "five":
            check(d[0][0]<0<d[0][1] and (d[1][0]>0)==(w!=10 and r==2))
            if w in PRINT:
                exact_b = endpoints(data["b",w,j],r,scheme,PRINT[w],0)
                check((minus(a,exact_b,1)[0]>0)==(r==2))
    for w in (8,12):
        print("Week",w,"four-pixel examples retaining full-data caps:",
              fmt([reversal(data,caps,w,j) for j in (1,2)]))
    print("PASS. Week 10 has no printed anchor. Values at week 10 repeat chart bounds.")


if __name__ == "__main__":
    main()
