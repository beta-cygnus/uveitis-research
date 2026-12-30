"""Exact support bounds for common reciprocal gains at weeks 8 and 12."""
import argparse
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
from statistics import mean
import sys


def check(ok, text):
    if not ok:
        raise ArithmeticError(text)


def assigned(dots, data, controls, case):
    # For these selected chart assignments use lambda = 1. Minimize the
    # linear residual independently over each mouse's reciprocal gain.
    panel, G, ranks, _ = case
    margin, slope = F(0), F(0)
    for j, group in enumerate(ranks):
        sign = 1-2*j
        def paired(w, wave):
            order = dots.ORDER[panel,w][1+2*j+int(wave=="b")]
            values = dots.points(data,w,j,wave,order)[0]
            return [mean(values[i:i+2]) for i in range(0,10,2)]
        for idx, a8, b8, a12 in zip(group,paired(8,"a"),paired(8,"b"),paired(12,"a")):
            a0,p0 = controls[panel,idx]
            final_a, final_p = a0+a12, p0+b8-a8
            coefficient = sign*(final_a-final_p)-20
            margin += min(coefficient*G,coefficient/G)-sign*(a0-p0)
            slope += abs(sign*final_a-20)
    check(margin>0 and slope>0,"Assigned exclusion")
    return margin/5, slope/5, margin/slope


def support(dots, data, controls, panel, G, e, lam, ranks=None, second=False):
    """Lower bound, allowing every pairing and omitting SEM and TV limits."""
    marks, bars, printed = data
    H,L = G,1/G
    source = bars if second else marks
    def axis(w,wave):
        row = marks[w,wave,"A"]
        return F(row["top_y"]),F(row["bottom_y"])
    def terms(j):
        sign = 1-2*j
        def values(w,wave):
            row = source[w,wave,"AB"[j]]
            return sorted((F(row["y"+str(k)]) for k in range(1,11)),
                          reverse=(j==0 if wave=="a" else j==1))
        a8,a12,b = values(8,"a"),values(12,"a"),values(8,"b")
        top,bot = axis(8,"b")
        hi,lo = dots.SCALES["b",8]
        bscale = (hi-lo)/(bot-top-2*e)
        for k in range(6):
            n = 2*k
            hbar = (k*H+(5-k)*L)/5
            # Upper bound on sign times the weighted b change. The first n
            # centered dots can shift together by at most 2e n (1-n/10).
            spread = sign*(n*mean(b)-sum(b[:n]))+2*e*n*(1-F(n,10))
            upper_b = hbar*(sign*printed[8][j]+F("0.05"))+(H-L)*bscale*spread/10
            def maximum_y(y):
                return sign*sum((H if i<n else L)*v for i,v in enumerate(y))/10+e*hbar
            yield -20*hbar-lam*upper_b,sign*hbar,maximum_y(a8),maximum_y(a12)
    def chart_a(w,signed_gain,signed_y):
        top,bot = axis(w,"a")
        hi,lo = dots.SCALES["a",w]
        return min(signed_gain*hi-(signed_y-signed_gain*(top+t))*(hi-lo)/(bot+u-top-t)
                   for t,u in product((-e,e),repeat=2))
    scores = {i:a-lam*p for (name,i),(a,p) in controls.items() if name==panel}
    def baseline(i,j):
        coeff = ([H-1]*i+[L-1]*(5-i),[1-H]*j+[1-L]*(5-j))
        def minimum(xs,ys):
            return sum(x*y for x,y in zip(sorted(xs),sorted(ys,reverse=True)))/5
        if ranks:
            return sum(minimum(c,[scores[idx] for idx in g]) for c,g in zip(coeff,ranks))
        return minimum(coeff[0]+coeff[1]+[F(0)]*(len(scores)-10),scores.values())
    return min(baseline(i,j)+u+v+lam*chart_a(8,a+b,c+d)+chart_a(12,a+b,f+g)
               for i,(u,a,c,f) in enumerate(terms(0))
               for j,(v,b,d,g) in enumerate(terms(1)))


def main(root):
    sys.path.insert(0,str(root/"validation/next/limits/mixedwitness"))
    import dots
    data,controls = dots.load(root)
    print("fixed allocation: panel, margin, coefficient sum, necessary reciprocal change")
    cases = {}
    for case in dots.CASES_DOT:
        cases[case[0]] = case
        print(case[0],*(f"{float(v):.8f}" for v in assigned(dots,data,controls,case)))
    print("all pairings: panel, G, pixels, roster, lambda, margins for readings 1 and 2")
    def report(name,G,e,lam,fixed=False):
        ranks = cases[name][2] if fixed else None
        values = [support(dots,data,controls,name,F(G),F(e),F(lam),ranks,s) for s in (False,True)]
        print(name,G,e,"selected" if fixed else "all",lam,*(f"{float(x):.7f}" for x in values))
        return min(values)
    check(report("Mdx","1.15",4,"1.45",True)>0,"Mdx roster")
    check(report("DMDnull","1.20",2,"1.80",True)>0,"DMDnull roster")
    report("DMDnull","1.20",4,"1.80",True)
    total = 0
    for name in ("DMDnull","Mdx2cv","Mdx5cv","Mdx"):
        n = sum(panel==name for panel,i in controls)
        total += comb(n,5)*comb(n-5,5)
        pixels,lam = (2,"1.45") if name=="Mdx" else (4,"2")
        check(report(name,"1.15",pixels,lam)>0,"Panel-wide exclusion")
    check(total==6070680,"Assignment total")
    check(report("Mdx","1.15",3,"1.45")>0,"Post hoc intermediate allowance")
    report("Mdx","1.15",4,"1.45")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root",type=Path)
    main(parser.parse_args().root or Path(__file__).resolve().parents[4])
