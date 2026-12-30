"""Aggregate Bristol-affiliated example. Offline with optional original figure check."""
import argparse
from csv import reader,writer
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
from io import StringIO
import re
import zlib

HERE = Path(__file__).resolve().parent
PDF = "1f60cd15e66620deb202c62c020b8f53fbbf9dbf6607af54bef2d7f92825bd04"
STREAM = "5e5cd5bc6989bd342804a8f495b46543a825c08c665672218741e08535021da4"
DAYS = (0,45,90,120,150,180)
PAIRS = [(0,t) for t in DAYS[1:]] + [(45,180)]
TOL = tuple(map(Q,("0","0.05","0.25","0.50")))
GAIN = tuple(Q(n,100) for n in (100,105,110,115,120,130,150))
COORDS = ("chart","unit","volts_at_top_uv","zero_y","top_y","day0_y","day45_y",
          "day90_y","day120_y","day150_y","day180_y")


def need(ok,why):
    if not ok:
        raise ValueError(why)


def dec(x,n=6):
    return f"{float(x):.{n}f}"


def checkcsv(name,rows,write):
    stream = StringIO()
    writer(stream,lineterminator="\n").writerows(rows)
    p = HERE/name
    if write:
        p.write_text(stream.getvalue(),encoding="utf8",newline="\n")
    need(stream.getvalue()==p.read_text(encoding="utf8"), "Stale "+name)


def source(path):
    """Page 5 Im0 is tissue imagery. The group markers are separately drawn vectors."""
    buf = path.read_bytes()
    need(sha256(buf).hexdigest()==PDF,"Different PDF version")
    x = zlib.decompress(buf[196785:])
    need(sha256(x).hexdigest()==STREAM,"Wrong content stream")
    text = x.decode("latin1")
    a0 = Q(re.search(r"1 0 0 1 116.9688 ([0-9.]+) cm\n0 0 m\n0 0 l\n0 80.375 l",text)[1])
    at = Q(re.search(r"1 0 0 1 114.4166 ([0-9.]+) cm\n0 0 m\n0 0 l\n2.552 0 l",text)[1])
    ticks = [Q(y)+Q(h)/2 for y,h in re.findall(
        r"\n349.959 ([0-9.]+) 3.731 ([0-9.]+) re",text)]
    need(len(ticks)==6 and ticks==sorted(ticks),"B ticks")
    paths = {}
    # Opposing endpoints of the first cubic quarter-circle, or corners of square.
    pat = r"1 0 0 1 ([0-9.]+) ([0-9.]+) cm\n0 0 m\n0 0 l\n([^\n]*)\n([^\n]*)\n"
    for m in re.finditer(pat,text):
        x,y = Q(m[1]),Q(m[2])
        if not 650<y<700 or not (124<x<231 or 360<x<468):
            continue
        first,second = m[3].split(),m[4].split()
        if len(first)==7 and first[-1]=="c" and first[-3]=="0" and Q(first[-2])<0:
            unit,dy = "control",Q(first[-2])
        elif len(first)==len(second)==3 and first[-2:]==["0","l"] and Q(second[-2])<0:
            unit,dy = "DM",Q(second[-2])
        else:
            continue
        if Q(2)<abs(dy)<Q(4):
            paths.setdefault(("a" if x<250 else "b",unit),[]).append((x,y+dy/2))
    rows = [COORDS]
    for wave,top,z,t in (("a",-200,a0,at),("b",500,ticks[0],ticks[-1])):
        for arm in ("control","DM"):
            pts = sorted(paths[wave,arm])
            need(len(pts)==6 and all(19<b[0]-a[0]<21 for a,b in zip(pts,pts[1:])),"Roster")
            rows.append((wave,arm,top,dec(z,4),dec(t,4),*[dec(y,4) for _,y in pts]))
    return rows


def coords():
    with (HERE/"coords.csv").open(encoding="utf8",newline="") as f:
        head,*rows = reader(f)
    need(tuple(head)==COORDS and len(rows)==4,"Source format")
    out = {}
    for wave,arm,*ns in rows:
        high,z,t,*ys = map(Q,ns)
        need(len(ys)==6 and all(z+1<y<t-1 for y in ys),"Chart range")
        out[wave,arm] = abs(high),z,t,dict(zip(DAYS,ys))
    for wave in "ab":
        need(out[wave,"control"][:3]==out[wave,"DM"][:3],"Unshared ticks")
    return out


def values(c,day,arm):
    def magnitude(record):
        h,z,t,y = record
        return h*(y[day]-z)/(t-z)
    a,b = [magnitude(c[w,arm]) for w in "ab"]
    return a,b,b-a


def envelope(c,start,stop,wave,hc,hd,radius):
    """Joint contrast range at fixed positive inverse gains, sharing panel calibration."""
    if wave=="peak":
        l,h = envelope(c,start,stop,"b",hc,hd,radius)
        a,b = envelope(c,start,stop,"a",hc,hd,radius)
        return l-b,h-a
    v,z,t,cc = c[wave,"control"]
    dd = c[wave,"DM"][3]
    marks = hd*dd[stop]-hc*cc[stop]-dd[start]+cc[start]
    choices = [v*(marks+(hc-hd)*(z+i)+(hc+hd+2)*k)/(t+j-z-i)
               for i,j,k in product((-radius,radius),repeat=3)]
    return min(choices),max(choices)


def gain_limits(c,start,stop,g,radius,shared):
    """Possible range of adjusted peak contrasts under a gain cap and row variation."""
    if shared:
        candidates = [(1/g,1/g),(g,g)]
    else:
        # All final peaks remain positive, so opposite corners are sufficient.
        candidates = [(1/g,g),(g,1/g)]
    vals = [envelope(c,start,stop,"peak",hc,hd,radius) for hc,hd in candidates]
    return min(v[0] for v in vals),max(v[1] for v in vals)


def threshold(c,start,stop,radius,shared):
    def ok(g):
        lo,hi = gain_limits(c,start,stop,g,radius,shared)
        return lo<=0<=hi
    if ok(Q(1)):
        return "1.000000"
    if shared:
        def difference(day):
            return envelope(c,day,day,"peak",Q(0),Q(0),radius)
        # Both are *negatives* of date-specific group differences. Opposite signs
        # for every allowed chart exclude any positive common multiplier.
        a,b = difference(start),difference(stop)
        if a[0]>0>b[1] or a[1]<0<b[0]:
            return "none"
    low,high = Q(1),Q(4)
    while high<128 and not ok(high):
        high*=2
    need(ok(high),"Increase bracket")
    for _ in range(36):
        m=(low+high)/2
        if ok(m):
            high=m
        else:
            low=m
    need(not ok(low) and ok(high) and dec(low)==dec(high),"Threshold precision")
    return dec(high)


def solve(c,start,stop,g,shared):
    """Smallest net amplitude allowance using one multiplier per group across a,b."""
    c0,d0,c1,d1 = [values(c,d,arm) for d in (start,stop) for arm in ("control","DM")]
    pr,pd = c1[2],d1[2]
    delta = d0[2]-c0[2]
    need(min(pr,pd)>0,"Signed peak not supported in this check")
    lo = max(1/g,(pd/g-delta)/pr)
    hi = min(g,(pd*g-delta)/pr)
    if lo>hi:
        return None
    if shared:
        if pr==pd:
            if delta:
                return None
        else:
            h=delta/(pd-pr)
            if not lo<=h<=hi:
                return None
            lo=hi=h
    def pair(hc):
        hd=(delta+pr*hc)/pd
        m=hd*d1[1]-hc*c1[1]-d0[1]+c0[1]
        return hd,m
    # U(hc) is linear-fractional between zero and saturation boundaries.
    lc,ld = min(c1[:2]),min(d1[:2])
    cuts={lo,hi}
    for q in (0,ld,-lc):
        def part(h):
            hd,m=pair(h)
            return m-q*(h+hd)
        ll,hh = part(lo),part(hi)
        if ll*hh<0:
            cuts.add((hh*lo-ll*hi)/(hh-ll))
    results = []
    for hc in cuts:
        hd,m=pair(hc)
        u = max(abs(m)/(hc+hd),(m-hd*ld)/hc,(-m-hc*lc)/hd)
        uc = max(-u, (-(m+hd*u))/hc)
        ud = (m+hc*uc)/hd
        need(1/g<=hc<=g and 1/g<=hd<=g and (not shared or hc==hd),"Gain")
        need(abs(uc)<=u and abs(ud)<=u and uc<=lc and ud<=ld,"Offset")
        for i in (0,1):
            need((d1[i]-ud)*hd-d0[i]==(c1[i]-uc)*hc-c0[i],"Contrasts")
        results.append((u,1/hc,1/hd,uc,ud))
    return min(results)


def peak_range(c,day,arm,radius):
    # A single mark in a panel: extrema when both ticks move against it.
    ranges = []
    for wave in "ab":
        high,z,t,ys=c[wave,arm]
        ranges.append(tuple(high*(ys[day]-z+i*2*radius)/(t-z) for i in (-1,1)))
    a,b=ranges
    return b[0]-a[1],b[1]-a[0]


def ratio_floor(c,g,radius,e):
    """Necessary lower bound on (gD/gC)_45/(gD/gC)_180, relative to day zero."""
    (a,b),(c1,d) = [[peak_range(c,t,arm,radius) for arm in ("control","DM")]
                    for t in (45,180)]
    # Same nonnegative s = P_control,0 - P_DM,0 at both dates.
    low,high = envelope(c,0,0,"peak",Q(0),Q(0),radius)
    need(low-2*e>=0 and min(b[0],c1[0])>e,"This argument needs positive terms")
    return min((b[0]-e+s/g)*(c1[0]-e)/((a[1]+e)*(d[1]+e+s*g))
               for s in (low-2*e,high+2*e))


def tables(c):
    vals=[("day","control_a","control_b","control_peak","DM_a","DM_b","DM_peak",
           "peak_DM_minus_control")]
    for t in DAYS:
        a,b=[values(c,t,k) for k in ("control","DM")]
        need(all(peak_range(c,t,k,max(TOL))[0]>0 for k in ("control","DM")),"Positivity")
        vals.append((t,*[dec(x) for x in (*a,*b,b[2]-a[2])]))
    diffs=[("reference","day","point_pad","a_low","a_high","b_low","b_high",
            "peak_low","peak_high","G_min_distinct","G_min_common")]
    solved=[("reference","day","G","gain","min_U","control_g","DM_g","control_u","DM_u")]
    ratios=[("point_pad","G","extra_error_uv","ratio_floor")]
    for start,stop in PAIRS:
        for rad in TOL:
            amps=[envelope(c,start,stop,k,Q(1),Q(1),rad) for k in ("a","b","peak")]
            diffs.append((start,stop,dec(rad,2),*[dec(x) for pair in amps for x in pair],
                          *[threshold(c,start,stop,rad,s) for s in (False,True)]))
        for shared in (False,True):
            prev=None
            for g in GAIN:
                sol=solve(c,start,stop,g,shared)
                a,b=gain_limits(c,start,stop,g,0,shared)
                need(bool(sol)==(a<=0<=b),"Check feasibility")
                need(not prev or (sol and sol[0]<=prev[0]),"Monotonicity")
                prev=sol
                solved.append((start,stop,dec(g,2),"common" if shared else "distinct",
                               *([dec(x) for x in sol] if sol else ["none","","","",""])))
    for rad,g,e in product(TOL,(Q("1.20"),Q("1.30"),Q("1.50")),(0,2,3)):
        ratios.append((dec(rad,2),dec(g,2),e,dec(ratio_floor(c,g,rad,e))))
    return (("means.csv",vals),("changes.csv",diffs),("joint.csv",solved),("ratio.csv",ratios))


def tests(c):
    g=Q("1.2")
    w={t:solve(c,0,t,g,False) for t in DAYS[1:]}
    need(all(w.values()),"One of five dates did not fit")
    need(dec(max(z[0] for z in w.values()))=="7.591073","Offset maximum")
    ratio=(w[45][2]/w[45][1])/(w[180][2]/w[180][1])
    need(ratio>=ratio_floor(c,g,Q(0),0)>Q("1.5868"),"Gain ratio")
    need(ratio_floor(c,g,Q("0.5"),2)>1>ratio_floor(c,g,Q("0.5"),3),"Reference robustness")
    # Identity test using one shared amplitude trace, and a common gain example.
    clone={k:c[k[0],"control"] for k in c}
    need(solve(clone,0,180,Q(1),True)==(0,1,1,0,0),"Identity")
    need(not solve(c,0,180,g,True) and solve(c,0,180,Q(3),True),"Common gain")
    need(not solve(c,45,180,Q(10),True),"Sign flip")
    print("PASS 5 fits, U", dec(max(z[0] for z in w.values())), "witness ratio",dec(ratio))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--pdf",type=Path)
    p.add_argument("--write",action="store_true")
    p.add_argument("--root",type=Path,help="Optional path to this analysis directory")
    args=p.parse_args()
    if args.root:
        HERE=args.root.resolve()
    if args.pdf:
        checkcsv("coords.csv",source(args.pdf),args.write)
    data=coords()
    tests(data)
    for name,rows in tables(data):
        checkcsv(name,rows,args.write)
    print("PASS means, 24 chart conditions, 84 joint cases and 36 ratio bounds")
