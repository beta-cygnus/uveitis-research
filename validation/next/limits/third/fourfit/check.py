"""Exact signed-peak construction for two displayed visits. No linkage is claimed."""
import argparse
import csv
from fractions import Fraction as F
import json
from math import sqrt
from pathlib import Path
from statistics import mean

RANKS = {"R":(5,6,7,15,16), "V":(9,14,10,11,12)}
ORDER = {
    (8,"R"): ("2819456703", "1634250789"),
    (8,"V"): ("1236574908", "8925140637"),
    (12,"R"):("3946572801", "4867190523"),
    (12,"V"):("0157382946", "7819263504"),
}
RANGES = {(8,"a"):(100,-100), (12,"a"):(50,-150),
          (8,"b"):(200,-300), (12,"b"):(100,-300)}
G,U = F("1.15"), F(20)
H,L = G-F("0.00001"), 1/G+F("0.00001")
S = F("3.995")


def need(ok, message):
    if not ok:
        raise ArithmeticError(message)


def read(file):
    with file.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def build(root, emit=False, interior=False):
    nxt = root/"validation/next"
    controls = {int(r["rank"]):(F(r["a_uv"]),F(r["b_uv"]))
                for r in read(nxt/"limits/scales/scales.csv")
                if r["panel"]=="Mdx" and r["log_level"]=="0.3" and r["reused"]=="0"
                and r["n_complete_eyes"]=="2"}
    marks = {(int(r["week"]),r["wave"],r["bar"]):r for r in read(nxt/"shayan/marks.csv")}
    bars = {(int(r["week"]),r["wave"][-1],r["bar"]):r for r in read(root/"errors/centres.csv")
            if r["wave"].startswith("DA_")}
    printed = {(int(r["week"]),"R" if r["series"]=="Reg-2.3" else "V"):F(r["da_b_change_uv"])
               for r in read(root/"mouse/means.csv")}
    need(len(set(RANKS["R"]+RANKS["V"]))==10,"Disjoint groups")
    h = dict.fromkeys(RANKS["R"]+RANKS["V"], L)
    h.update(dict.fromkeys((5,6,7,15,9),H))
    rows, caps = [], []

    def wave(w,arm,q,delta):
        key = w,q,"A" if arm=="R" else "B"
        r,b = marks[key],bars[key]
        hi,lo = RANGES[w,q]
        t,z = (F(r[x]) for x in ("top_y","bottom_y"))
        need(all(marks[w,q,"A"][x]==marks[w,q,"B"][x] for x in ("top_y","bottom_y")),"Shared ticks")
        if q=="a":
            top,bot = t+(S if w==8 else -S),z-S
            if interior and w==12:
                top += F("0.18")
                bot += F("0.02")
                # Additional visual estimates from the same panel, not extra data.
                for label,center in [(0,"1482.348"),(-50,"1544.392"),(-100,"1606.348")]:
                    predicted = top+(hi-label)*(bot-top)/(hi-lo)
                    need(abs(predicted-F(center))<4,"Supplementary interior tick")
        else:
            top,bot = (t+S,z-F("3.555")) if w==8 else (t,z)
        scale = (hi-lo)/(bot-top)
        need(max(abs(top-t),abs(bot-z),abs(top+hi/scale-F(b["zero"])))<4,"Ticks or zero")
        raw = [F(r["y"+str(i)]) for i in range(1,11)]
        if q=="a":
            y = [x+(S if arm=="R" else -S) for x in raw]
            if (w,arm)==(8,"R"):
                y[4] -= F("0.38")
            if (w,arm)==(12,"V"):
                y[0] += F("1.87")
        else:
            shift = top+(hi-printed[w,arm])/scale-mean(raw)
            if w==8:
                y = [x+((10*shift-2*S)/8 if i<8 else S) for i,x in enumerate(raw)]
                if arm=="V":
                    for i in range(8):
                        y[i] += F("3.8")*(1 if i in (3,7) else -F(1,3))
            else:
                y = [x+shift for x in raw]
                if arm=="R":
                    y[2] += delta
                    y[4] -= delta
        order = list(map(int,ORDER[w,arm][int(q=="b")]))
        need(sorted(order)==list(range(10)),"Dot permutation")
        vals = [hi-(y[i]-top)*scale for i in order]
        if q=="b":
            need(mean(vals)==printed[w,arm],"Exact printed mean")
        return top,bot,order,[y[i] for i in order],vals,b,raw

    def signals(w,delta=F(0)):
        return {(arm,q):wave(w,arm,q,delta) for arm in RANKS for q in "ab"}

    def contrast(chart,q):
        # Difference R minus V of changes, before the net trough terms.
        return sum((1 if arm=="R" else -1)*mean(
            h[idx]*(controls[idx][int(q=="b")]+change)-controls[idx][int(q=="b")]
            for idx,change in zip([i for i in ranks for _ in (0,1)],chart[arm,q][4]))
            for arm,ranks in RANKS.items())

    def peak(chart):
        return contrast(chart,"b")-contrast(chart,"a")

    # Solve week 8 for the one interior gain. At week 12 adjust two R b dots
    # equally and oppositely to preserve their printed mean.
    first = signals(8)
    r0 = peak(first)
    h[12] = H
    r1 = peak(first)
    h[12] = L+(H-L)*r0/(r0-r1)
    s0,s1 = peak(signals(12)),peak(signals(12,F(1)))
    delta = s0/(s0-s1)
    need(all(1/G < x < G for x in h.values()),"Gain limits")
    for w,chart in ((8,first),(12,signals(12,delta))):
        need(peak(chart)==0,"Peak contrast")
        u = contrast(chart,"a")/sum(mean(h[i] for i in ranks) for ranks in RANKS.values())
        need(abs(u)<U,"Shift limit")
        residual = [F(0),F(0)]
        minima,negatives = [],[]
        for arm,ranks in RANKS.items():
            sign = 1 if arm=="R" else -1
            for q in "ab":
                top,bot,order,y,vals,bar,raw = chart[arm,q]
                need(all(top<yy<bot and abs(yy-raw[i])<4 for yy,i in zip(y,order)),"Dot limits")
                mid = (F(bar["bottom"])+F(bar["top"]))/2
                half = (F(bar["bottom"])-F(bar["top"]))/2
                sem2 = sum(((y[i]+y[i+1])/2-mean(y))**2 for i in range(0,10,2))/20
                tol = 4-abs(mean(y)-mid)
                need(half>tol>0 and (half-tol)**2<sem2<(half+tol)**2,"SEM caps")
                caps.append(float(abs(mean(y)-mid))+abs(sqrt(sem2)-float(half)))
            for slot in range(10):
                idx = ranks[slot//2]
                row = dict(arm=arm,week=w,rank=idx,slot=slot,h=str(h[idx]),u=str(sign*u))
                final = []
                for k,q in enumerate("ab"):
                    top,bot,order,y,vals,_,_ = chart[arm,q]
                    value = controls[idx][k]+vals[slot]
                    corrected = h[idx]*(value-sign*u)
                    minima.extend((value,corrected))
                    final.append(value)
                    residual[k] += sign*(corrected-controls[idx][k])/10
                    row.update({q+"_top":str(top),q+"_bottom":str(bot),
                                q+"_dot":order[slot],q+"_y":str(y[slot])})
                if final[1]<final[0]:
                    negatives.append((arm,idx,slot,float(final[1]-final[0])))
                rows.append(row)
        need(min(minima)>0 and residual==[0,0],"Positive a and b, both corrected contrasts")
        expected = [("R",16,8),("R",16,9)] if w==8 else []
        need([v[:3] for v in negatives]==expected,"Signed peak locations")
        if not emit:
            print("Week",w,"absolute shift",float(abs(u)),"min a or b",float(min(minima)),
                  "negative peaks",negatives)
    if emit:
        print(json.dumps(dict(panel="Mdx",rows=rows),separators=(",",":")))
    else:
        print("V rank 12 reciprocal gain",float(h[12]),"week 12 adjustment",float(delta),
              "largest SEM cap error",max(caps))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--interior", action="store_true")
    args = parser.parse_args()
    root = args.root or next(path for path in Path(__file__).resolve().parents
                             if (path/"validation/next/shayan/marks.csv").is_file())
    build(root, args.json, args.interior)
