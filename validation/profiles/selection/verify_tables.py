"""Independent checks of the two fictional grids. Uses only the stored tables."""
from argparse import ArgumentParser
from collections import Counter
from csv import DictReader
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path


def rows(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(DictReader(stream))


def selection(table):
    # 512 units make every reader-by-field margin and the model intersection
    # integral across this grid. Outcome and quality rates remain fractions.
    n = 512
    seen = set()
    for raw in table:
        r = {k:F(v) for k,v in raw.items()}
        names = ("hidden","shared","real_pass","hidden_pass","loss_accepted",
                 "other_accepted","real_loss","hidden_loss")
        setting = tuple(r[k] for k in names)
        seen.add(setting)
        p,rho,f,g,u,v,w,z = setting
        x,y = n*(1-p), n*p

        def both(t):
            cases = product(range(2),range(4),range(4))
            return F(sum(a<t and (a if coin<2*rho else b)<t for coin,a,b in cases),32)

        def possible(size, readers, field):
            # Each candidate intersection must leave four nonnegative cells.
            assert all(k.denominator==1 for k in (size,readers,field))
            return [i for i in range(int(min(readers,field))+1) if size-readers-field+i>=0]

        a,b = x*both(3), y*both(2)
        genuine = possible(x,a,x*f)
        hidden = possible(y,b,y*g)
        m,k = a*f,b*g
        total = m+k
        assert total.denominator==1
        fixed = [s for s in hidden if genuine[0]<=total-s<=genuine[-1]]
        lost = m*w+k*z
        qualified = lost*u + (total-lost)*v
        expected = dict(
            reader_selected=(a+b)/n, reader_hidden_share=b/(a+b),
            selected=total/n, hidden_share=k/total,
            free_min_hidden_share=F(hidden[0],hidden[0]+genuine[-1]),
            free_max_hidden_share=F(hidden[-1],hidden[-1]+genuine[0]),
            same_n_min_hidden_share=fixed[0]/total, same_n_max_hidden_share=fixed[-1]/total,
            pre_quality_loss_share=lost/total, tested=qualified/n,
            tested_loss=lost*u/n, tested_hidden_loss=k*z*u/n,
            tested_loss_share=lost*u/qualified, missed_real_loss=(x*w-m*w*u)/n)
        for name,value in expected.items():
            assert r[name]==value,(setting,name,r[name],value)
    assert len(table)==len(seen)==972
    one,two,three = F(1,4), F(1,2), F(3,4)
    expected = {(*cell,*accept,*loss) for cell in product(
                    (one,two,three),(0,two,1),(two,three,1),(0,one,two,three))
                for accept in ((two,three),(three,two),(1,1))
                for loss in ((three,one),(two,two),(one,three))}
    assert seen == expected


def signal(table):
    # For this grid only, strengths differ tenfold. On each side of q=1
    # there is just one interleaving. Ties at q=1 can only add constraints.
    seen = set()
    for r in table:
        names = ("input_q","response_g","allowed_q_min","tolerance")
        q,g,low,e = (F(r[k]) for k in names)
        mode = r["error_pattern"]
        assert low in (F(1,2),1) and F(r["allowed_q_max"])==2
        seen.add((q,g,low,e,mode))
        hi,lo = e.denominator+e.numerator, e.denominator-e.numerator
        x = (42,231,420)
        y = tuple(462*g*q/(s+q) for s in (10,1,F(1,10)))
        multiple = lcm(*(j.denominator for j in y))
        values = [int(j*multiple) for j in x+y]

        def feasible(seq):
            lower = 0
            for amp in seq:
                if lower>amp*hi:
                    return False
                lower = max(lower,amp*lo)
            return True

        counts = Counter()
        dimensions = {"exact":0,"visit":2,"peak":6}[mode]
        for errors in product((19,20,21),repeat=dimensions):
            if dimensions==0:
                errors = (20,)*6
            elif dimensions==2:
                errors = (errors[0],)*3+(errors[1],)*3
            a,b,c,p,t,v = [i*j for i,j in zip(values,errors)]
            up = feasible((a,p,b,t,c,v))
            down = feasible((p,a,t,b,v,c))
            reject = not (up or (low<1 and down))
            middle = 5*t<=4*b
            if reject and low<1:
                # Explicit alternative at q=1/2: a larger scale still fits.
                alt = y[0]/42
                assert alt>1
                j,h = alt.numerator,alt.denominator
                assert feasible((p*h,a*j,t*h,b*j,v*h,c*j))
            if reject and low==1:
                # At least one same-strength decrease precludes every g>=1.
                assert a*lo>p*hi or b*lo>t*hi or c*lo>v*hi
            counts.update(n=1,ref_fall=middle,high_fall=5*v<=4*c,reject_fixed=reject,
                          all_scales_below_one=reject and low==1,
                          reject_despite_no_ref_fall=reject and not middle)
        for name,value in counts.items():
            assert int(r[name])==value,(r,name,value)
    assert len(table)==len(seen)==112
    expected = {(*cell,e,mode) for cell in product((1,F(5,4),F(3,2),2),(F(3,4),1),(F(1,2),1))
                for e in (0,F(1,20),F(1,10)) for mode in ("exact","visit","peak")
                if e or mode=="exact"}
    assert seen == expected


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--profiles",type=Path,default=Path(__file__).resolve().parents[1])
    folder = parser.parse_args().profiles
    selection(rows(folder/"selection.csv"))
    signal(rows(folder/"signal.csv"))
    print("PASS. 972 selection and 112 signal settings checked independently.")
