"""All ordered, disjoint groups of five WT mice. Integer arithmetic, no resampling."""
import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb,lcm
from bounds import GAINS,TARGETS,cutoff
from contrast import HERE,combined,need,read,save,summary

LEVELS = ("0.3","-0.7","-1.7")
W = (8,12)
# U applies once to a change. E applies to each date. Never apply both.
ERRORS = ((0,0),(5,0),(15,0),(0,4),(0,15))
HEADER = ("wave","log_level","panel","n_mice","px","G","net_U","per_date_E",
          "pairs","different_8","different_12","different_both",
          "shared_8","shared_12","shared_both")


def jobs():
    values = defaultdict(list)
    for r in read(HERE/"scales/scales.csv"):
        if int(r["reused"]) or r["n_complete_eyes"]!="2":
            continue
        for t in TARGETS:
            k = t,r["log_level"],r["panel"]
            values[k].append(F(r["p_uv" if t=="peak" else "b_uv"]))
    need(len(values)==24,"Expected four current panels, two outcomes and three levels")
    return [(k,tuple(values[k])) for k in sorted(values,key=lambda k:-len(values[k]))]


def groups(xs, k=5):
    # A candidate group can be the first or second arm. The bit at position j
    # records whether that group's members are disjoint from the current group.
    n = len(xs)
    need(n>=2*k,"Insufficient panel")
    base = lcm(*(v.denominator for v in xs))
    weights = [int(v*base) for v in xs]
    ordered = sorted((sum(weights[i] for i in c),c) for c in combinations(range(n),k))
    sums = [s for s,c in ordered]
    flags = [0]*n
    full = (1<<len(sums))-1
    for j,(_,c) in enumerate(ordered):
        for i in c:
            flags[i] |= 1<<j
    eligible = []
    for _,c in ordered:
        z = full
        for i in c:
            z &= ~flags[i]
        need(z.bit_count()==comb(n-k,k),"Disjoint count")
        eligible.append(z)
    return k*base, sums, eligible


def exceeds(sums,eligible,max_per_group,right,left,constant):
    """Count allowed pairs with right*S_V + left*S_R >= constant."""
    need(right>0 and left>0,"Nonpositive slope")
    if (right+left)*sums[-1]<constant:
        return 0
    if (right+left)*sums[0]>=constant:
        return len(sums)*max_per_group
    # For ascending S_R, the lower cutoff for S_V can only move left.
    v = len(sums)
    total = 0
    for a,bits in zip(sums,eligible):
        while v and sums[v-1]*right+a*left>=constant:
            v -= 1
        total += (bits>>v).bit_count()
    return total


def separated(sums,eligible,max_per_group,lo,hi):
    """Allowed pairs with S_V - S_R <= lo OR >= hi, inclusive integers."""
    if lo>=hi-1:
        return len(sums)*max_per_group
    span = sums[-1]-sums[0]
    if lo < -span and hi > span:
        return 0
    total = 0
    for s,bits in zip(sums,eligible):
        a,b = bisect_right(sums,s+lo), bisect_left(sums,s+hi)
        total += (bits>>b).bit_count()+max_per_group-(bits>>a).bit_count()
    return total


def ceil(q):
    return -(-q.numerator//q.denominator)


@lru_cache(None)
def constants(target, px, g, u, e):
    ks = tuple(cutoff(w,px,target,g,u,e) for w in W)
    # Verify one reading can attain both lower bounds. The gain and chart
    # coordinates are free to vary by week, the group membership is fixed.
    need(any(all(cutoff(w,px,target,g,u,e,True,j)==k for w,k in zip(W,ks))
             for j in (1,2)), "No common digitization")
    cs = tuple(cutoff(w,px,target,F(1)) for w in W)
    need(any(all(cutoff(w,px,target,F(1),0,0,True,j)==c for w,c in zip(W,cs))
             for j in (1,2)), "No common reading at G=1")
    return ks,cs


def batch(job):
    (target,level,panel),xs = job
    n = len(xs)
    if n<10:
        return []
    denom, sums, valid = groups(xs)
    m = comb(n-5,5)
    total = len(sums)*m
    need(total==comb(n,10)*comb(10,5),"Allocation total")
    start = F(sums[0],denom)
    for w in W:
        lowest = min(summary(combined(w,4,target))[:4])
        need(start+min(lowest,0)>max(sum(z) for z in ERRORS),"Need signed-amplitude bounds")
    out = []
    counted = {}
    def counts(g,k,c,u,e):
        if g==1:
            return (int(k<=0)*total,)*2
        # Different gains. Multiply XV + G XR >= k/(G-1) by common denominator.
        key = g, k
        if key not in counted:
            lim = ceil(k*denom*g.denominator/(g-1))
            counted[key] = exceeds(sums,valid,m,g.denominator,g.numerator,lim)
        # Shared gain. At either reciprocal extreme the contrast can be nonpositive.
        hi = ceil((c-2*u-2*(1+g)*e)*denom/(g-1))
        lo = -ceil((c-2*u-2*(1+1/g)*e)*denom/(1-1/g))
        if (lo,hi,"shared") not in counted:
            counted[lo,hi,"shared"] = separated(sums,valid,m,lo,hi)
        return counted[key], counted[lo,hi,"shared"]
    for px,g,(u,e) in product((2,4),GAINS,ERRORS):
        ks,cs = constants(target,px,g,u,e)
        a,b = zip(*(counts(g,k,c,u,e) for k,c in zip(ks,cs)))
        # Each criterion is nested in one threshold (ks or cs), so both
        # questions can be asked on exactly the same two baseline groups.
        need(all(0<=y<=x<=total for x,y in zip(a,b)), "Ordering")
        out.append((target,level,panel,n,px,f"{float(g):.2f}",u,e,total,*a,min(a),*b,min(b)))
    return out


def compute(pool=None):
    todo = jobs()
    mapped = map(batch,todo) if pool is None else pool.map(batch,todo)
    rows = sorted(r for tab in mapped for r in tab)
    need(len(rows)==1200,"Missing work")
    return [HEADER]+rows


def summary_rows(rows):
    table = defaultdict(lambda:[0]*7)
    for r in rows[1:]:
        key = r[:2]+r[4:8]
        table[key] = [x+y for x,y in zip(table[key],r[8:])]
    return [HEADER[:2]+HEADER[4:]]+[k+tuple(z) for k,z in sorted(table.items())]


def selftest():
    # Ties and inclusive thresholds, with direct triple and pair checks.
    for n,k in [(6,2),(7,3),(11,5)]:
        xs = [F((7*i*i)%5+1,3) for i in range(n)]
        den,sums,bits = groups(xs,k)
        options = [(sum(xs[i] for i in c)/k,set(c)) for c in combinations(range(n),k)]
        pairs = [(int(a*den),int(b*den)) for a,l in options for b,r in options if l.isdisjoint(r)]
        m = comb(n-k,k)
        for z in (-3,0,1,3,7,10,16,28,43,89,223):
            need(sum(2*b+3*a>=z for a,b in pairs)==exceeds(sums,bits,m,2,3,z),"Count ≥")
            need(sum(b-a<=-z or b-a>=z+1 for a,b in pairs)==separated(sums,bits,m,-z,z+1),"Count outside")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    selftest()
    allrows = compute()
    tab = summary_rows(allrows)
    for name,rows in (("allocations",allrows),("summary",tab)):
        save(HERE/(name+".csv"),rows,args.write)
    for row in tab[1:]:
        if row[1]=="0.3" and row[2]==4 and row[4:6]==(0,0):
            print(*row)
    print("PASS",len(allrows)-1,"panel cases and",len(tab)-1,"summaries")


if __name__=="__main__":
    main()
