"""Compare mean changes at a reciprocal gain bound. All arithmetic rational."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import sys
from contrast import HERE, WEEKS, combined, need, points, save

GAINS = tuple(F(x, 100) for x in (100,105,110,115,120))
TARGETS = ("peak","b")


@lru_cache(None)
def minimizer(w, px, target, g, anchor=True, reading=0):
    # Multiplying the contrast by G gives the linear objective v−G²r.
    domain = combined(w,px,target,anchor) if not reading else points(w,reading,px,anchor,target)
    return min(domain, key=lambda pair:(pair[1]-g*g*pair[0],pair))


def diff_min(xr, xv, r, v, g, u=0, e=0):
    """Lower bound, different group gains. U is net and E is per date."""
    need(g>=1 and min(xr,xv,u,e)>=0 and u*e==0, "Parameter domain")
    need(min(xr+r,xv+v)>=u+e and min(xr,xv)>=e,"Negative endpoint possible")
    return (xv+v-u-e)/g-xv - (g*(xr+r+u+e)-xr) - 2*e


def shared_min(xr, xv, r, v, g, u=0, e=0):
    need(g>=1 and min(xr,xv,u,e)>=0 and u*e==0, "Parameter domain")
    return min((v-r-2*(u+e)-(z-1)*(xv-xr))/z-2*e for z in (1/g,g))


@lru_cache(None)
def cutoff(w,px,target,g,u=0,e=0,anchor=True,reading=0):
    r,v = minimizer(w,px,target,g,anchor,reading)
    # Independent gains erase a positive contrast if (G-1)(XV+G XR) ≥ this.
    return v-g*g*r-(g*g+1)*u-(g+1)**2*e


def equal_threshold(w,px,target,g,u=0,e=0):
    """Lowest equal starting scale permitting erasure, if positive finals."""
    need(g>1, "At G=1 starting scale is irrelevant")
    return cutoff(w,px,target,g,u,e)/(g*g-1)


def error_limit(w,px,target,g,xr,xv):
    """Signed allowance before loss of sign. A negative result means no margin."""
    free = cutoff(w,px,target,g)-(g-1)*(xv+g*xr)
    return free/(g*g+1),free/(g+1)**2


def check():
    for w, px, target, g in product(WEEKS,(2,4),TARGETS,GAINS):
        r,v = minimizer(w,px,target,g)
        need(cutoff(w,px,target,g)==min(y-g*g*x for x,y in combined(w,px,target)), "Extremum")
        for xr,xv in [(150,150),(150,450),(450,150)]:
            for u,e in [(0,0),(10,0),(0,7)]:
                d = diff_min(xr,xv,r,v,g,u,e)
                actual = [((xv+v+dv)/gv-xv-((xr+r+dr)/gr-xr)+d0)
                          for gv,gr in product((1/g,g),repeat=2)
                          for dv,dr in product((u+e,-u-e),repeat=2) for d0 in (-2*e,2*e)]
                need(d==min(actual), "Differing gains")
                need(g*d==cutoff(w,px,target,g,u,e)-(g-1)*(xv+g*xr), "Cutoff")
                sr,sv = minimizer(w,px,target,F(1))
                need(shared_min(xr,xv,sr,sv,g,u,e)>=d,"Relaxation")
        if g>1:
            h = equal_threshold(w,px,target,g)
            if h>=max(-r,-v,0):
                need(diff_min(h,h,r,v,g)==0,"Equality should be reachable")
                need(diff_min(h+1,h+1,r,v,g)<0, "Crossing not attained")


    # A shared multiplier optimizes the unweighted difference, not v−G²r.
    g = F("1.15")
    r,v = minimizer(10,4,"peak",g)
    sr,sv = minimizer(10,4,"peak",F(1))
    need(shared_min(150,340,r,v,g)>0>shared_min(150,340,sr,sv,g), "Check common gain")


def main():
    check()
    rows = [("wave","week","px","G","reg_change","vit_change",
             "equal_baseline_zero_uv","assumed_X_both","minimum_contrast",
             "net_signed_margin","per_date_signed_margin")]
    for target, w, px, g in product(TARGETS,WEEKS,(2,4),GAINS):
        r,v = minimizer(w,px,target,g)
        h = equal_threshold(w,px,target,g) if g>1 else None
        for x in (120,160,200,300,400,550,950):
            # Here r and v are the optimizing means. Other points may violate
            # positive endpoints at 120. Including fewer points cannot lower it.
            if x+min(r,v)<0:
                continue
            z = (g,r,v,h,x,diff_min(x,x,r,v,g),*error_limit(w,px,target,g,x,x))
            rows.append((target,w,px,*["" if k is None else f"{float(k):.7f}" for k in z]))
        if px==4 and g>1:
            print(target,w,float(g),"H",round(float(h),3),"margin if equal X=300",
                  *[round(float(d),2) for d in error_limit(w,px,target,g,300,300)])
    save(HERE/"bounds.csv",rows,"--write" in sys.argv)
    print("PASS",len(rows)-1,"group scenarios")


if __name__=="__main__":
    main()
