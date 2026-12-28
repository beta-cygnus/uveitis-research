"""Verify B416 trough-mobility certificates. No network, rendering, or signal processing."""
from __future__ import annotations
import argparse
import csv
from fractions import Fraction as Q
import hashlib
from pathlib import Path
import re
import sys
import zlib

HERE = Path(__file__).resolve().parent
C = Q(250 * 14, 1141)  # µV per y quantum, down is positive
H = Q(2140, 200)       # x quanta per displayed ms
G, L = Q(11,10), Q(9,10)
U = Q(84151,9900)
STEPS = (3,4,5,6)
STRENGTHS = (Q(1,10),Q(3,10),Q(1),Q(3))
DATES = ("base","later")
# Solve step 6 by linear interpolation between (12,2) and (17,4) on the later
# report, or between (8,1) and (13,3) on the earlier one for the reverse sign.
X = 12 + (U/C-2)*Q(5,2)
Y = 8 + (U/(C*G)-1)*Q(5,2)
# Refer to nominal chart quanta. Not new readings.
HITS = {
    ("later",X): (1,1+(X-13)/2,1+(X-13)/2,U/C),
    ("later",Q(17)): (1,3,3,4),
    ("base",Y): ((Y-8)/4,(Y-9)/4,2+(Y-9)/2,U/(G*C)),
}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def key(v,i):
    return ("B416","OD",v,"DA",str(i))


def data(folder):
    sys.path.insert(0,str(folder/"audit"))
    import geometry as geom
    reports = geom.indexed(folder/"reports.csv", geom.KEY)
    marks = geom.indexed(folder/"audit"/"markers.csv", geom.FIELDS[:5])
    table = geom.indexed(folder/"printed.csv", geom.FIELDS[:5])
    for v in DATES:
        check(reports[key(v,6)[:4]]["division_uv"] == "250", "display scale")
        for i in STEPS:
            check(table[key(v,i)]["label"] == "Single", "wrong strength labels")
    return geom, reports, marks, table


def sample(points, x):
    """Vertical displacement relative to the marked vertex, in display quanta."""
    for (l,a),(r,b) in zip(points,points[1:]):
        if l <= x <= r:
            return a+Q(b-a,r-l)*(x-l)
    raise ValueError("out of displayed timing range")


def clock(early, late, slack):
    """Maximize d1-G*d0 for one timing error on both dates, by all breakpoints."""
    cut = 4*(H+Q(slack,200))
    candidates = {Q(0),Q(slack),cut}
    # Away from the origin, each side of each of these two curves is monotone.
    for points, bias in ((early,slack),(late,-slack)):
        for x,_ in points:
            if 0 <= abs(x)+bias <= cut:
                candidates.add(Q(abs(x)+bias))
    return max(sample(late,d*(s+slack))-G*sample(early,d*max(0,s-slack))
               for s in candidates for d in (-1,1))


def geometry(root, sources):
    geom,reports,markers,table = sources
    curves = {}
    for visit in DATES:
        k = key(visit,6)[:4]
        report = reports[k]
        _,animal,filename = report["path"].split("/")
        src, = root.glob("*/"+animal+"/"+filename)
        blob = src.read_bytes()
        check(hashlib.sha256(blob).hexdigest()==report["sha256"],"PDF edition")
        rows = list(geom.raw_report(blob,report,table,[]))
        for row in rows:
            check(row == tuple(markers[row[:5]][f] for f in geom.FIELDS),"marker mismatch")
        chunks = []
        for part in re.finditer(rb"/Length (\d+)[^\n]*\n>>\nstream\n",blob):
            b = blob[part.end():part.end()+int(part[1])]
            t = (zlib.decompress(b) if b.startswith(b"x") else b).decode("latin1")
            if "1.120 w" in t:
                chunks.append(t)
        strokes = geom.lines("".join(chunks),"1.120")
        check(len(strokes)==6*511,"vertex count")
        for i in STEPS:
            seg = strokes[(i-1)*511:i*511]
            trace = [s[:2] for s in seg]+[seg[-1][2:]]
            rec = markers[key(visit,i)]
            ax,ay = int(rec["ax"]),int(rec["ay"])
            # Align using both axes, with exact equality to the stored cross.
            ctr, = [j for j,(x,y) in enumerate(trace)
                    if x-trace[0][0]==ax and y-trace[0][1]==ay]
            xx,yy = trace[ctr]
            pts = [(x-xx,yy-y) for x,y in trace[ctr-13:ctr+14]]
            check(min(y for x,y in pts) == 0 and pts[13] == (0,0), "archived trough")
            check(all(p[0]<q[0] for p,q in zip(pts,pts[1:])), "increasing time")
            curves[visit,i] = pts
    for (v,x), values in HITS.items():
        for i,z in zip(STEPS,values):
            points = curves[v,i]
            check(sample(points,x) == z,"counterfactual shift")
            if x==17:
                check(points[13+4]==(17,z),"common vertex")
    for v,j,delta in (("later",3,2),("base",2,1)):
        p = curves[v,6]
        check(p[13+j][1] == delta and max(y for x,y in p[13-j:14+j]) == delta,
              "threshold bracket")
        for d in (-1,1):
            arm = [p[13+d*j][1] for j in range(14)]
            check(arm == sorted(arm),"step 6 monotonicity")
    p,r = [curves[v,6] for v in DATES]
    check(clock(p,r,0)==clock(p,r,1)==1,"both-date timing envelope")
    check(max(sample(r,s*(H+1)) for s in (-1,1))==Q(77,40) and
          max(sample(r,s*(H+1+Q(1,200))) for s in (-1,1))==Q(1541,800),"1 ms envelope")
    # Restrict to weak sampled minima. Compare endpoints to both neighbors,
    # even outside the allowed window. Include one extra x quantum for rounding.
    for points, goal in ((p,0),(r,2)):
        eligible = [y for (_,prev),(x,y),(_,nxt) in zip(points,points[1:],points[2:])
                    if abs(x)<=4*(H+Q(1,200))+1 and y <= min(prev,nxt)]
        check(max(eligible) == goal, "local-minimum maximum")
    return curves


def envelope(curves):
    seq = [curves[v,6] for v in DATES]
    rows = [["window","base_max_quanta","later_max_quanta"]]
    for j in range(1,5):
        rows.append([f"{j}_vertices",*(max(y for x,y in p[13-j:14+j]) for p in seq)])
    for j in (1,2,4):
        rows.append([f"{j}_ms_vertices",*(max(y for x,y in p if abs(x)<=j*H) for p in seq)])
        rows.append([f"{j}_ms_linear",*(max(sample(p,j*H),sample(p,-j*H)) for p in seq)])
    rows.append(["4_ms_local",*(max(y for (_,prev),(x,y),(_,nxt) in zip(p,p[1:],p[2:])
                                  if abs(x)<=4*H and y <= min(prev,nxt)) for p in seq)])
    return [list(map(str,row)) for row in rows]


def amplitudes(table,v,wave):
    return [Q(table[key(v,i)][wave+"_uv"]) for i in STEPS]


def check_fit(table,g,u):
    # Anchored earlier profile from the fixed-input calculation.
    a,b,x,y = [amplitudes(table,v,w) for v in DATES for w in ("a","b")]
    A = (a[0]/G,a[1]/G,Q(64),Q(83))
    B = (Q(190),b[1]/L,b[2]/L,b[3]/L)
    check(1/G <= g <= G, "gain")
    for W,V in ((A,a),(B,b)):
        for i in range(3):
            low,high = sorted(W[i:i+2])
            check(low>0 and high**2*STRENGTHS[i]<=low**2*STRENGTHS[i+1],"K=1/2")
        check(all(L*w<=v<=G*w for w,v in zip(W,V)), "earlier")
    check(list(A)==sorted(A) and B[0]<=B[1]>=B[2]>=B[3], "shape")
    for W,V in ((A,x),(B,y)):
        check(all(0 < L*(g*w+j)<=v<=G*(g*w+j) for w,v,j in zip(W,V,u)), "later")


def robust(marks, table):
    # Unknown location within half a display quantum and a half last printed digit.
    eps, half = Q(1,200), Q(1,2)
    errors = {}
    for v in DATES:
        for j in STEPS:
            k = key(v,j)
            m,t = marks[k],table[k]
            diff = [Q(t[w])/C-int(m["ay"])+int(m[label])
                    for w,label in (("a_uv","ny"),("b_uv","by"))]
            check(max(0,*diff)-min(0,*diff)<=1, "inconsistent marker quantization")
            errors[v,j] = (max(-half,max(diff)-half-eps/C),
                           min(half,min(diff)+half+eps/C))
    low0,high0 = errors["base",6]
    low1,high1 = errors["later",6]
    check((low0,high1)==(Q(10243,100000),-Q(28957,100000)), "trough rounding")
    slack = high1+half+G*(half-low0)
    low = U-eps/G-G*eps/L
    check((Q(2)+slack)*C < low and (G*(high0+half)+half-low1)*C < low,"local minimum")
    # Relax the total plotted grid lengths by one display quantum independently.
    # Lower/upper e bounds increase with the vertical span, C decreases.
    k0,k1 = key("base",6),key("later",6)
    def relaxed(k, span, sign):
        terms = [(Q(table[k][w])+sign*eps)*span/3500-int(marks[k]["ay"])+int(marks[k][label])
                 for w,label in (("a_uv","ny"),("b_uv","by"))]
        return (min if sign==1 else max)(0,*terms)+sign*half
    slack2 = relaxed(k1,1142,1)+half+G*(half-relaxed(k0,1140,-1))
    widest = (2+slack2)*Q(3500,1140)
    check(widest < low and Q(1541,800) < 2,"grid sensitivity")
    print("Rounded need %.5f, upper 1 ms %.5f, weak local %.5f, common %.5f uV" %
          (low,(Q(77,40)+slack)*C,(2+slack)*C,(1+slack)*C))
    print("Additionally varying both grid lengths, upper %.5f uV" % widest)


def replay(rows,marks,table):
    z = {k:(Q(x),Q(y)) for k,x,y in rows[1:]}
    check(len(z)==11 and all(0<=min(e)<=max(e)<25 for e in z.values()),"support")
    for keys in (["1_vertices","2_vertices","3_vertices","4_vertices"],
                 ["1_ms_linear","2_ms_linear","4_ms_linear"],
                 ["1_ms_vertices","2_ms_vertices","4_ms_vertices"]):
        for i in (0,1):
            col = [z[k][i] for k in keys]
            check(col == sorted(col), "window nesting")
    b=amplitudes(table,"base","b")
    y=amplitudes(table,"later","b")
    check(b[1]/G>b[2]/L and y[3]/G-G*b[3]/L==U, "last required")
    check(X/H==Q(27576613,21186000) and H<Y<X<17<2*H,"linear threshold")
    check(z["1_ms_linear"]==(Q(52,25),Q(67,40)) and z["4_ms_local"]==(0,2), "one ms or local")
    check(max(C*z["1_ms_linear"][1],G*C*z["1_ms_linear"][0],C*z["3_vertices"][1],
              G*C*z["2_vertices"][0],C*z["4_ms_local"][1]) < U, "exclusions")
    check((10*U/C).denominator!=1,"fixed caps incompatible with vertices")
    for v,x,g in (("later",X,G),("later",Q(17),Q(109,100)),("base",Y,G)):
        u=[z*C*(G if v=="base" else 1) for z in HITS[v,x]]
        check_fit(table,g,u)
        check(u[-1]==(4*C if x==17 else U),"offset")
        if v=="later":
            check(max(u)==u[-1],"largest shift")
        if v=="base":
            check_fit(table,G,[0,0,0,U])  # reverse sign, earlier step 6 only
        print("reverse convention, base" if v=="base" else v,
              "display lag %.6f ms, gain %.2f, u"% (x/H,g),[round(float(y),4) for y in u])
    robust(marks,table)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pig",type=Path,default=HERE.parents[1]/"pig",help="validation/next/pig")
    cli.add_argument("--raw",type=Path,help="published ERG directory")
    args = cli.parse_args()
    sources = data(args.pig.resolve())
    with (HERE/"limits.csv").open(encoding="utf8",newline="") as f:
        rows = list(csv.reader(f))
    if args.raw:
        check(rows==envelope(geometry(args.raw,sources)),"derived supports")
        print("PASS both source reports and all mobility summaries")
    replay(rows,*sources[2:])
    print("PASS unchanged-input certificates for K=1 and K=1/2")


if __name__=="__main__":
    main()
