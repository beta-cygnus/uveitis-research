"""A constructed sign counterexample. No measured subjects match across studies."""
import argparse
import csv
from fractions import Fraction as Q
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import mean

G = Q("1.15")
RANKS = {"A": (1,2,3,4,12), "B": (5,6,7,9,11)}
# Zero-based row ranks, ascending y, within each separate wave and series.
# Each listed pair contributes a synthetic bilateral mean. The order matches RANKS.
PAIR = {("a","A"): ((2,8),(3,9),(4,6),(5,7),(0,1)),
        ("b","A"): ((0,7),(1,6),(2,5),(3,4),(8,9)),
        ("a","B"): ((0,8),(1,2),(3,5),(4,6),(7,9)),
        ("b","B"): ((0,2),(1,5),(3,9),(4,7),(6,8))}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def source(root):
    base = root/"validation/next"
    m = {(r["wave"],r["bar"]): r for r in read(base/"shayan/marks.csv")
         if r["week"]=="12"}
    caps = {(r["wave"][-1],r["bar"]): r for r in read(root/"errors/centres.csv")
            if r["week"]=="12" and r["wave"] in ("DA_a","DA_b")}
    b = {r["series"]:Q(r["da_b_change_uv"]) for r in read(root/"mouse/means.csv")
         if r["week"]=="12"}
    printed = {"A":b["Reg-2.3"],"B":b["Vit_D-15"]}
    need(list(printed.values())==[Q("-94.1"),Q("-22.3")],"Reported b changes")
    control = {int(r["rank"]): (Q(r["a_uv"]),Q(r["b_uv"]))
               for r in read(base/"limits/scales/scales.csv")
               if r["panel"]=="Mdx2cv" and r["log_level"]=="0.3"
               and r["n_complete_eyes"]=="2" and r["reused"]=="0"}
    need(len(control)==16 and len(set(sum(RANKS.values(),())))==10,"Panel")
    for w in "ab":
        for tick in ("top_y","bottom_y"):
            need(m[w,"A"][tick]==m[w,"B"][tick],"Common axis")
    return m,caps,printed,control


def marks(data,w,s,k):
    """k=0 imposes the same coordinates on both readings at two pixels.
    k=1,2 uses the corresponding single reading with a three-pixel shift.
    """
    m,caps,printed,_ = data
    r,c = m[w,s],caps[w,s]
    plots = [sorted(Q(row["y%d"%j]) for j in range(1,11)) for row in (r,c)]
    if k:
        plots = [plots[k-1]]
    pad = 3 if k else 2
    top,bottom = (Q(r[t]) for t in ("top_y","bottom_y"))
    high,low = (50,-150) if w=="a" else (100,-300)
    slope = Q(high-low)/(bottom-top)
    if w=="a":
        # One common axis displacement in both series, plus opposed dot shifts.
        top -= pad
        bottom -= pad
        y = [(min(pair)+pad if s=="A" else max(pair)-pad) for pair in zip(*plots)]
    else:
        y0 = [mean(pair) for pair in zip(*plots)]
        delta = top+(high-printed[s])/slope-mean(y0)
        y = [u+delta for u in y0]
    need(Q(high-low)/(bottom-top)==slope and all(top<u<bottom for u in y),"Axis")
    need(abs(top-Q(r["top_y"]))<=pad and abs(bottom-Q(r["bottom_y"]))<=pad,"Ticks")
    need(max(abs(v-u) for row in plots for v,u in zip(row,y))<=pad,"Dots")
    need(abs(top+high/slope-Q(c["zero"]))<=pad,"Zero tick")
    need(sorted(y)==y,"Rank order")
    pairs = PAIR[w,s]
    need(sorted(i for pair in pairs for i in pair)==list(range(10)),"Use each dot")
    avg = mean(y)
    sem2 = sum(((y[i]+y[j])/2-avg)**2 for i,j in pairs)/20
    center = (Q(c["top"])+Q(c["bottom"]))/2
    half = (Q(c["bottom"])-Q(c["top"]))/2
    room = (4 if k else 2)-abs(center-avg)
    need(room>=0 and max(0,half-room)**2<=sem2<=(half+room)**2,"SEM caps")
    cap_error = float(abs(center-avg))+abs(sqrt(sem2)-float(half))
    changes = [high-(u-top)*slope for u in y]
    if w=="b":
        need(mean(changes)==printed[s],"Mean b")
    return [(changes[i],changes[j]) for i,j in pairs],cap_error


def compare(initial,final,low):
    """Return V minus R after correcting P at the unit with variable gain."""
    return mean(v*h-p for p,v,h in zip(initial[5:],final[5:],low[5:])) - \
           mean(v*h-p for p,v,h in zip(initial[:5],final[:5],low[:5]))


def trial(data,k):
    initial, final, cap_errors, magnitudes = [],[],[],[]
    for s in "AB":
        da, ea = marks(data,"a",s,k)
        db, eb = marks(data,"b",s,k)
        cap_errors.extend((ea,eb))
        for rank, ds, dt in zip(RANKS[s],da,db):
            a,b = data[-1][rank]
            # Both synthetic sides receive the measured bilateral mean at baseline.
            aa,bb = [a+d for d in ds],[b+d for d in dt]
            magnitudes.extend((a,b,*aa,*bb))
            initial.append(b-a)
            final.append(mean(bb)-mean(aa))
    need(min(magnitudes)>0 and min(initial)>0,"Positive wave magnitudes and starting peaks")
    need(sum(p<0 for p in final)==1 and final[4]<0,"One negative final peak")
    need(mean(final[:5])>0 and mean(final[5:])>0,"Positive group means")
    limits = (1/G,G)
    group = min(compare(initial,final,[r]*5+[v]*5) for r,v in product(limits,repeat=2))
    individual = min(compare(initial,final,h) for h in product(limits,repeat=10))
    neg = sum(max(-p,0) for p in final)/5
    need(individual==group-(G-1/G)*neg,"Negative-part correction")
    signed = tuple((G if p>=0 else 1/G) if i<5 else (1/G if p>=0 else G)
                   for i,p in enumerate(final))
    need(compare(initial,final,signed)==individual,"Attaining gains")
    need(individual<0<group,"Sign must differ")
    print(("both","first","second")[k],"max cap px, min wave, R and V final means, min P, "
          "group, mouse", *(f"{float(x):.6f}" for x in
          (max(cap_errors),min(magnitudes),mean(final[:5]),mean(final[5:]),min(final),group,individual)))


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root",type=Path)
    data = source(p.parse_args().root or Path(__file__).resolve().parents[4])
    for k in (0,1,2):
        trial(data,k)
    print("PASS 3 synthetic allocations, all gain corners, both printed means and all SEM caps")
