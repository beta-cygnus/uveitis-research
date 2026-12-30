"""Rational support bounds for all splits. No population scanner dependencies."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from math import comb, sqrt
from collections import defaultdict
import argparse
import csv

G = F(6,5)
DATES = (8,12)
SCALES = {("a",8):(100,-100),("b",8):(200,-300),
          ("a",12):(50,-150),("b",12):(100,-300)}
NAMES = ("DMDnull","Mdx2cv","Mdx5cv","Mdx")
# Post hoc multipliers. The proof checks these fixed choices, no search needed.
LAM = {("0.3",8):(129,131,138,108),("0.3",12):(118,119,126,99),
       ("-0.7",12):(59,54,47,48)}


def require(ok,msg):
    if not ok:
        raise ArithmeticError(msg)


def read(p):
    with p.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def inputs(root):
    v = root/"validation/next"
    src = {(int(r["week"]),r["wave"],r["bar"]):r
           for r in read(v/"shayan/marks.csv")}
    old = {(int(r["week"]),r["wave"][-1],r["bar"]):r
           for r in read(root/"errors/centres.csv") if r["wave"].startswith("DA_")}
    b = {(int(r["week"]),r["series"]):F(r["da_b_change_uv"])
         for r in read(root/"mouse/means.csv")}
    means = {w:(b[w,"Reg-2.3"],b[w,"Vit_D-15"]) for w in DATES}
    wt = defaultdict(list)
    for row in read(v/"limits/scales/scales.csv"):
        level,group = row["log_level"],row["panel"]
        if row["reused"]=="0" and level in ("0.3","-0.7"):
            require(row["n_complete_eyes"]=="2","Incomplete")
            a,p = F(row["a_uv"]), F(row["p_uv"])
            require(a+p==F(row["b_uv"]) and a>0 and p>0,"Baseline")
            wt[level,group].append((a,p))
    require(all(len(wt[level,g])==(12 if g=="DMDnull" else 16)
                for level,g in product(("0.3","-0.7"),NAMES)),"Sample counts")
    return src,old,means,wt


def dots(row):
    return tuple(sorted(F(row["y"+str(k)]) for k in range(1,11)))


def corners(data,w,j,px):
    src,old,means,_ = data
    rows = [src,old][j-1]
    for col in ("top_y","bottom_y"):
        require(src[w,"a","A"][col]==src[w,"a","B"][col],"Axis")
    t,z = [F(src[w,"a","A"][key]) for key in ("top_y","bottom_y")]
    h,l = SCALES["a",w]
    rm,vm = [sum(dots(rows[w,"a",s]))/10 for s in "AB"]
    r,v = means[w]
    radius = F(1,20) if px else F(0)
    b = tuple(product((r-radius,r+radius),(v-radius,v+radius)))
    a = set()
    for i,k,dr,dv in product((-px,px),repeat=4):
        scale = F(h-l)/(z+k-t-i)
        a.add((h-(rm+dr-t-i)*scale,h-(vm+dv-t-i)*scale))
    return sorted(a),b


def support(rows,chart,lam):
    """Upper bound on signed common shift for any admissible two-wave fit."""
    q = sorted(a-lam*p for a,p in rows)
    a,b = chart
    bounds = []
    for x,y in product((1/G,G),repeat=2):
        coeff = sorted([1-x]*5+[y-1]*5+[F(0)]*(len(q)-10))
        baseline = sum(i*z for i,z in zip(coeff,q))/5
        top = max(y*v-x*r for r,v in a)
        bottom = min(y*v-x*r for r,v in b)
        bounds.append((baseline+(1+lam)*top-lam*bottom)/(x+y))
    return max(bounds)


def universal(data):
    wt = data[-1]
    for (level,w),tunings in LAM.items():
        threshold = 20 if level=="0.3" else 5
        total = 0
        print("level",level,"week",w)
        for panel,k in zip(NAMES,tunings):
            rows = wt[level,panel]
            n = len(rows)
            total += comb(n,5)*comb(n-5,5)
            for j in (1,2):
                fit = [support(rows,corners(data,w,j,px),F(k,100)) for px in (0,4)]
                require(fit[0]<=fit[1]<-threshold,"Exclusion failed")
                print(panel,j,*[f"{float(x):.6f}" for x in fit])
        require(total==6070680,"All ordered splits")


def equal(data):
    # For equal starting means and U=0, A must lie on a line A=kB+c.
    # For any relevant B the extreme A values come from chart corners.
    for j,pad in product((1,2),(2,4)):
        nominal,_ = corners(data,12,j,0)
        require(max(v-r for r,v in nominal)<0,"Week 12 nominal sign")
        slopes = {}
        for w in DATES:
            a,b = corners(data,w,j,pad)
            slopes[w] = [((v-r)/(d-c),(v-r)*c/(d-c)-r)
                         for (r,v),(c,d) in product(a,b)]
        require(min(k for k,c in slopes[8])>max(k for k,c in slopes[12]),"Slopes")
        upper = max((d-c)/(k-h) for k,c in slopes[8] for h,d in slopes[12])
        # Use the least possible b change gap and largest possible r_b.
        bs = corners(data,8,j,pad)[1]
        br,bv = max(x for x,y in bs),min(y for x,y in bs)
        lower = (bv-G*G*br)/(G*G-1)
        if pad==2:
            require(upper<lower,"Two-pixel contradiction")
            continue
        amax = max(k*x+c for x in (lower,upper) for k,c in slopes[12])
        required_G2 = (upper+bv)/(upper+br)
        require(lower>F("346.47") and upper<F(381) and amax<F("54.28")
                and required_G2>F("1.1772")**2,"Necessary bound")
        print("reading",j,"B min/max, A max, required G",
              *[f"{float(x):.7f}" for x in (lower,upper,amax,sqrt(required_G2))])
    require(all(a>F("54.28") for rows in data[-1].values() for a,p in rows),"Small scale")


def get_data():
    p = argparse.ArgumentParser()
    p.add_argument("--root",type=Path)
    return inputs(p.parse_args().root or Path(__file__).resolve().parents[4])


if __name__=="__main__":
    data = get_data()
    universal(data)
    equal(data)
    print("PASS full-support exclusions and necessary conditions")
