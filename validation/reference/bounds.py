"""Exact eye-count logic for Chu Fig. 17F. No eye identities or cohort sizes assumed."""
from fractions import Fraction as F
from functools import lru_cache


def any_limits(k, m):
    """k passing, m failing observed eyes. Every contributing animal has 1 or 2."""
    a = (k+1)//2
    return F(a, a+m), F(k, max(k, (k+m+1)//2))


def recorded(k, m):
    if any(type(x) is not int or x < 0 for x in (k,m)) or k+m == 0:
        raise ValueError("Supply nonnegative counts and at least one recorded eye")
    lo, hi = any_limits(m, k)
    return any_limits(k, m), (1-hi, 1-lo)


def rounded(label):
    # Nearest whole percent. Include both half-points to cover ties conservatively.
    return F(2*label-1,200), F(2*label+1,200)


def envelope(label):
    lo, hi = rounded(label)
    return ((lo/(2-lo), min(1,2*hi)), (max(0,2*lo-1), 2*hi/(1+hi)))


@lru_cache(maxsize=256)
def missed(p, u, complete_only):
    """Bounds on ANY, ALL, at most u singletons per observed eye. See README."""
    a = (1-u) if complete_only else (1+u)
    lower_any = (p-u)/a if complete_only else p/a
    lower_all = (2*p-1-u)/a
    upper_all = p/a if complete_only else (p+u)/a
    return ((max(0,lower_any), min(1,2*upper_all)), (max(0,lower_all), min(1,upper_all)))


def possibilities(k, m):
    """Enumerate all unlabeled allocations. Each yields singles, observed, paired, completed.

    For the last item emit two completions, assigning every absent fellow a
    failure or every absent fellow a pass. Both statistics are monotone.
    """
    for mixed in range(min(k,m)+1):
        for pp in range((k-mixed)//2+1):
            for ff in range((m-mixed)//2+1):
                ps, fs = k-2*pp-mixed, m-2*ff-mixed
                h, s = pp+mixed+ff, ps+fs
                obs = F(pp+mixed+ps,h+s), F(pp+ps,h+s)
                paired = (F(pp+mixed,h), F(pp,h)) if h else None
                low = obs[0], F(pp,h+s)
                high = F(pp+mixed+s,h+s), obs[1]
                yield s, obs, paired, low, high


def verify():
    checked = 0
    for n in range(1,25):
        for k in range(n+1):
            p = F(k,n)
            values = [set(), set()]
            for s,obs,paired,low,high in possibilities(k,n-k):
                checked += 1
                u = F(s,n)
                for i, y in enumerate(obs):
                    values[i].add(y)
                if paired:
                    for y,(l,r) in zip(paired,missed(p,u,True)):
                        assert l <= y <= r
                for x,y,(l,r) in zip(low,high,missed(p,u,False)):
                    assert l <= x <= y <= r
            assert tuple((min(v),max(v)) for v in values)==recorded(k,n-k)
    print("Enumerated allocations through 24 eyes:",checked)

    for name, label in (("CFA",67),("EAU",17)):
        print(name, "ANY then ALL:", envelope(label))
    for a,b in zip(envelope(67),envelope(17)):
        assert a[0] > b[1]
    c,e = rounded(67)[0],rounded(17)[1]
    for paired in (True,False):
        for i,delta in enumerate((c-2*e,2*c-1-e)):
            threshold = delta if paired else delta/2
            assert missed(c,threshold,paired)[i][0]==missed(e,threshold,paired)[i][1]
            print("Complete pairs" if paired else "Both eyes",
                  ("ANY","ALL")[i], "sufficient u <", threshold, f"({float(threshold):.2%})")

    # Invented examples only. CFA has one FF pair, EAU one PP pair.
    cfa = [(0,0)]+[(1,)]*8+[(0,)]*2
    eau = [(1,1)]+[(0,)]*10
    for rows,label in ((cfa,67),(eau,17)):
        p = F(sum(map(sum,rows)),sum(map(len,rows)))
        l,r = rounded(label)
        assert l<p<r
    def rates(rows):
        return tuple(F(sum(map(f,rows)),len(rows)) for f in (any,all))
    def fill(rows, value):
        return [r if len(r)==2 else r+(value,) for r in rows]
    assert rates(cfa)==(F(8,11),F(8,11)) and rates(eau)==(F(1,11),F(1,11))
    assert rates(cfa[:1])==(0,0) and rates(eau[:1])==(1,1)
    assert rates(fill(cfa,0))==(F(8,11),0) and rates(fill(eau,1))==(1,F(1,11))
    print("PASS sharp recorded limits, sensitivity checks and two reversals")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O to perform the checks")
    verify()
