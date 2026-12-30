"""A single week-0 trough error must work for both follow-ups."""
from itertools import product
from joint import HERE, F, CAPS, bases, candidates, need, save, verify
import sys

DATES = (8,12)


def instance(key,base,j,px,g,shared):
    header = (key,j,px,f"{float(g):.2f}","common" if shared else "different")
    allpts = [list(candidates(w,j,px,g,base,shared)) for w in DATES]
    if not all(allpts):
        missing = "+".join(str(w) for w,pp in zip(DATES,allpts) if not pp)
        return [(*header,"excluded at "+missing,*([""]*13))]
    chosen = [min(p,key=lambda c:(abs(c[0])/(1+2*c[2]),c[1],c[2])) for p in allpts]
    net = max(min(abs(c[0]) for c in pp) for pp in allpts)
    # Sharp lower bound, because even a free baseline must respect each date.
    e = max(abs(m)/(1+2*z) for m,t,z,ext in chosen)
    # Let the week-0 errors be +b for R, −b for V, and the follow-up errors
    # be −d and +d. A feasible shared pair must obey m = d + 2*z*b.
    lo = max([-e]+[(m-e)/(2*z) for m,t,z,ext in chosen])
    hi = min([ e]+[(m+e)/(2*z) for m,t,z,ext in chosen])
    need(lo<=hi,"Independent minima did not certify a common reference")
    b = (lo+hi)/2
    rows = []
    for w,c in zip(DATES,chosen):
        m,t,z,ext = c
        gr,gv,_,ra,va,rb,vb = verify(w,j,px,g,base,c,True)
        d = m-2*z*b
        need(abs(b)<=e and abs(d)<=e,"Marker exceeded its bound")
        for xr,xv,r,v in zip(*base,(ra,rb),(va,vb)):
            need(min(xr-b,xv+b,xr+r+d,xv+v-d)>=0,"Negative corrected magnitude")
            need((xr+r+d)/gr-(xr-b)==(xv+v-d)/gv-(xv+b),"Different changes")
        vals = (net,e,b,gr,gv,d,ra,va,rb,vb,lo,hi)
        rows.append((*header,"fit",w,*[f"{float(x):.9f}" for x in vals]))
    return rows


def main():
    rows = [("scale","reading","px","G","model","status","week","net_limit",
             "per_date_limit","baseline_R","gain_R","gain_V","later_V","a_R","a_V",
             "b_R","b_V","baseline_R_lo_at_witness","baseline_R_hi_at_witness")]
    n = 0
    for (key,base),j,px,g,shared in product(bases().items(),(1,2),(0,2,4),CAPS,(False,True)):
        pair = instance(key,base,j,px,g,shared)
        n += len(pair)==2
        if shared:
            need(len(pair)==1,"Unexpected common-gain fit")
        if px==4 and not shared and g==F("1.15"):
            print(key,j,pair[0][5],pair[0][7:10])
        rows.extend(pair)
    need(n==79 and len(rows)==368,"Scenario count")
    save(HERE/"reference.csv",rows,"--write" in sys.argv)
    print("PASS 288 two-date scenarios, 79 sharp fits with a fixed reference, 209 excluded")


if __name__=="__main__":
    main()
