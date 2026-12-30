"""Exact simultaneous mean-change test with chart uncertainty.

Work in t=hV/(hR+hV), z=1/(hR+hV), h=1/gain. A line is
coefficient_t, coefficient_z, intercept. Polygons include segments and points.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations,product
import sys
from contrast import HERE,need,points,read,save

ZERO = F(0),F(0),F(0)
CAPS = tuple(F(i,100) for i in (105,110,115,120,130,150))


def val(q,p):
    return q[0]*p[0]+q[1]*p[1]+q[2]


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


def clip(poly,q):
    """Intersect an ordered convex polygon with q>=0."""
    out = []
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da,db = val(q,a),val(q,b)
        if da>=0:
            out.append(a)
        if da*db<0:
            out.append(tuple((da*y-db*x)/(da-db) for x,y in zip(a,b)))
    return list(dict.fromkeys(out))


def bases():
    out = {}
    for arm,ranks in [("R",(1,2,3,4,5)),("V",(6,7,8,11,12))]:
        rows = [r for r in read(HERE/"scales/scales.csv")
                if r["panel"]=="DMDnull" and r["log_level"]=="0.3" and int(r["rank"]) in ranks]
        need(len(rows)==5,"Control split missing")
        out[arm] = tuple(sum(F(r[k+"_uv"]) for r in rows)/5 for k in ("a","b"))
    return {"DMDnull":(out["R"],out["V"]),
            "equal_950_1414":((F(464),F(1414)),)*2,
            "equal_144_276":((F(132),F(276)),)*2,
            "equal_300_600":((F(300),F(600)),)*2}


def line(xr,xv,mark):
    r,v = mark
    return xr+xv+r+v,xr-xv,-xr-r


@lru_cache(None)
def domains(w,j,px):
    # Split only where the lower or upper envelope changes.
    ys = [points(w,j,px,True,wave) for wave in ("a","b")]
    cuts = {F(0),F(1)}
    for marks in ys:
        for (r,v),(s,u) in combinations(marks,2):
            d = (v+r)-(u+s)
            if d and 0 < (r-s)/d < 1:
                cuts.add((r-s)/d)
    pieces = []
    cut = sorted(cuts)
    for lo,hi in zip(cut,cut[1:]):
        t = (lo+hi)/2
        def fn(row):
            return t*row[1]-(1-t)*row[0]
        extremes = tuple((min(y,key=fn),max(y,key=fn)) for y in ys)
        if pieces and pieces[-1][2]==extremes:
            lo = pieces.pop()[0]
        pieces.append((lo,hi,extremes))
    return pieces


def candidates(w,j,px,g,base,shared=False):
    h = F(1,2)
    start = [(h,h/g),(1/(1+g*g),g/(1+g*g)),(h,g*h),(g*g/(1+g*g),g/(1+g*g))]
    if shared:
        start = [(h,h/g),(h,h*g)]
    for lo,hi,ext in domains(w,j,px):
        poly = clip(clip(start,(1,0,-lo)),(-1,0,hi))
        if not poly:
            continue
        (la,ua),(lb,ub) = [[line(base[0][i],base[1][i],p) for p in marks]
                            for i,marks in enumerate(ext)]
        # The possible normalized common offsets are the interval intersection.
        poly = clip(clip(poly,sub(ua,lb)),sub(ub,la))
        if not poly:
            continue
        choices = {ZERO, la, lb, sub(ZERO,ua), sub(ZERO,ub)}
        for obj in choices:
            cell = poly
            for q in choices:
                cell = clip(cell,sub(obj,q))
                if not cell:
                    break
            for t,z in cell:
                l,u = max(val(a,(t,z)) for a in (la,lb)),min(val(a,(t,z)) for a in (ua,ub))
                m = max(l,min(F(0),u))
                need(abs(m)==val(obj,(t,z)) and l<=m<=u,"Bad objective")
                yield m,t,z,ext


def verify(w,j,px,g,base,c,per_date=False):
    m,t,z,ext = c
    gr,gv = z/(1-t),z/t
    need(1/g<=gr<=g and 1/g<=gv<=g,"Gain outside bound")
    e = m/(1+2*z) if per_date else m
    # Positive e means later V above, later R below. For the per-date
    # interpretation the source-date signs are opposite.
    ref = e if per_date else 0
    found = []
    for i,wave in enumerate(("a","b")):
        xr,xv = base[0][i],base[1][i]
        p,q = ext[i]
        l,u = val(line(xr,xv,p),(t,z)),val(line(xr,xv,q),(t,z))
        allv = [val(line(xr,xv,y),(t,z)) for y in points(w,j,px,True,wave)]
        need(l==min(allv) and u==max(allv),"Envelope")
        lam = (m-l)/(u-l) if l<u else F(0)
        need(0<=lam<=1,"Unattainable chart pair")
        r,v = ((1-lam)*x+lam*y for x,y in zip(p,q))
        dr,dv = (xr+r+e)/gr-xr+ref,(xv+v-e)/gv-xv-ref
        need(dr==dv,"Shared change lost")
        need(min(xr-ref,xv+ref,xr+r+e,xv+v-e)>=0,"Signed wave detected")
        found.extend((r,v))
    return gr,gv,e,*found


def fit(w,j,px,g,base,shared=False):
    pts = list(candidates(w,j,px,g,base,shared))
    if not pts:
        return None
    net = min(pts,key=lambda c:(abs(c[0]),c[1],c[2]))
    daily = min(pts,key=lambda c:(abs(c[0])/(1+2*c[2]),c[1],c[2]))
    v1 = verify(w,j,px,g,base,net)
    v2 = verify(w,j,px,g,base,daily,True)
    return v1,v2


def main():
    rows = [("scenario","week","reading","px","G","gain_model","net_U","date_E",
             "net_gain_R","net_gain_V","net_u_V","a_change_R","a_change_V",
             "b_change_R","b_change_V","date_gain_R","date_gain_V","date_later_V")]
    cross = {(r["baseline"],int(r["week"]),F(r["G"])):r["minimum_U_uv"]
             for r in read(HERE/"jointcheck/examples.csv")}
    seen = set()
    for (key,b),w,j,g,shared in product(bases().items(),(8,12),(1,2),CAPS,(False,True)):
        prev = None
        for px in (0,2,4):
            sol = fit(w,j,px,g,b,shared)
            if not shared and j==1 and px==0 and (key,w,g) in cross:
                k = key,w,g
                seen.add(k)
                need(bool(cross[k])==bool(sol),"Independent feasibility")
                if sol:
                    need(abs(abs(sol[0][2])-F(cross[k]))<F(1,10**8),"Independent U")
            fields = ("",)*12
            if sol:
                a,d = sol
                fields = tuple(f"{float(x):.10f}" for x in (abs(a[2]),abs(d[2]),*a,*d[:3]))
            need(not prev or sol and all(abs(z[2])<=abs(y[2]) for z,y in zip(sol,prev)),"Nesting")
            prev = sol
            rows.append((key,w,j,px,f"{float(g):.2f}","common" if shared else "different",*fields))
            if not shared and g in (F("1.10"),F("1.15"),F("1.20")) and j==1 and px==4:
                print(key,w,str(float(g)),*(fields[:2] if sol else ["no fit"]))
    need(len(seen)==len(cross)==18,"Independent cases missing")
    save(HERE/"joint.csv",rows,"--write" in sys.argv)
    print("PASS",len(rows)-1,"cases, including",len(seen),"independent controls")


if __name__=="__main__":
    main()
