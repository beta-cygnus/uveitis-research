"""Exact adjacent-segment replay of ranges.csv. Python standard library only.

Propagate squared amplitude intervals forward on each chain, keeping
monomial bounds in Q=q^(2K) and G=g^2. No log or float enters a decision.
"""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEVELS = (10,30,100,300)  # effective inputs scaled by 100
SLOPES = ('0.5','1','2','4','8')
PCTS = ('0','5','10','20')
GAINS = ('fixed','ten','free')


def check(ok, why):
    if not ok:
        raise ValueError(why)


class Root:
    """Positive d-th root of r. Cross-power comparison is exact."""
    def __init__(self,r,d=1):
        self.r, self.d = F(r),d
        check(self.r > 0 and d>0,'positive root')

    def __lt__(self,other):
        common = gcd(self.d,other.d)
        return self.r**(other.d//common) < other.r**(self.d//common)

    def matches(self,rounded):
        v = F(rounded)
        delta = F(1,2*10**9)
        return v>delta and (v-delta)**self.d <= self.r <= (v+delta)**self.d


def add(rule,key,r):
    if key not in rule or r<rule[key]:
        rule[key] = r


def chain(samples, k, pct, peak):
    """A record is (nominal strength, visit 0/1, positive measured magnitude).

    At each knot the squared response lies between the largest lower and
    smallest upper terms. A term (r,a,b) represents r*Q^a*G^b.
    """
    lows, highs, rules = [],[],{}

    def require(lo,hi):
        add(rules,(lo[1]-hi[1],lo[2]-hi[2]),hi[0]/lo[0])

    for i,(x,t,y) in enumerate(samples):
        if i:
            prev,v,_ = samples[i-1]
            # Squared ratio cap across the adjacent segment is c*Q^(t-v).
            c = F(x,prev)**k
            if i<=peak:
                highs = [(r*c,a+t-v,b) for r,a,b in highs]
            else:
                lows = [(r/c,a-t+v,b) for r,a,b in lows]
        lo = ((100*y/(100+pct))**2,0,-t)
        hi = ((100*y/(100-pct))**2,0,-t)
        # Propagation cannot shrink the previous interval. Only new bounds
        # need comparison with the propagated interval.
        for u in highs:
            require(lo,u)
        for l in lows:
            require(l,hi)
        lows.append(lo)
        highs.append(hi)
    return rules


def combine(left,right):
    both = left.copy()
    for key,r in right.items():
        add(both,key,r)
    return both


def project(rules,gain,k,bright):
    """All conditions are Q^a G^b <= r with b in {-1,0,1}."""
    direct, upper, inverse = {},{},{}
    for (a,b),r in rules.items():
        add({0:direct,1:upper,-1:inverse}[b],a,r)
    if gain!='free':
        cap = F(1) if gain=='fixed' else F(121,100)
        add(upper,0,cap)
        add(inverse,0,cap)
    # A positive G exists exactly when every lower bound meets every upper.
    for a,r in upper.items():
        for b,s in inverse.items():
            add(direct,a+b,r*s)
    if direct.get(0,1)<1:
        return None
    lo,hi = (Root(1),Root(3)) if bright else (Root(F(1,3)),Root(1))
    for a,r in direct.items():
        if a>0:
            hi = min(hi, Root(r,a*k))
        if a<0:
            lo = max(lo, Root(1/r,-a*k))
    return None if hi<lo else (lo,hi)


def unions(curves,k,pct):
    spans = {g:[] for g in GAINS}
    for bright in (False,True):
        # Adjacent nominal strengths are at least threefold apart. Order
        # switches only at 1 and at the two endpoints in this domain.
        def order(w):
            return [(x,t,curves[w,t,j]) for j,x in enumerate(LEVELS)
                    for t in ((0,1) if bright else (1,0))]
        a = chain(order('a'),k,pct,7)
        b = order('b')
        for peak in range(8):
            rules = combine(a,chain(b,k,pct,peak))
            if rules.get((0,0),1)<1:
                continue
            for g in GAINS:
                interval = project(rules,g,k,bright)
                if interval is not None:
                    spans[g].append(interval)
    for g,raw in spans.items():
        merged = []
        for l,h in sorted(raw,key=lambda pair:pair[0]):
            if not merged or merged[-1][1]<l:
                merged.append([l,h])
            else:
                merged[-1][1] = max(merged[-1][1],h)
        yield g,merged


def eligible(pig):
    def read(path):
        with path.open(encoding='utf8',newline='') as f:
            data = {}
            for r in csv.DictReader(f):
                if r['eye']=='OD' and r['adapt']=='DA' and int(r['step'])>=3:
                    k = r['animal'],('base','later').index(r['visit']),int(r['step'])-3
                    check(k not in data,'duplicate row')
                    data[k] = r
            return data
    markers, table = read(pig/'audit'/'markers.csv'),read(pig/'printed.csv')
    animals = {a for a,t,k in table}
    check(len(animals)==12 and markers.keys()==table.keys()==
          {(a,t,j) for a in animals for t in range(2) for j in range(4)},'roster')
    for a in sorted(animals):
        keys = [(a,t,j) for t in range(2) for j in range(4)]
        if all(int(markers[key]['ay'])-max(int(markers[key][v]) for v in ('ny','by'))>2
               and F(table[key]['b_ms'])>F(table[key]['a_ms']) for key in keys):
            curves = {(w,t,j):F(table[a,t,j][w+'_uv']) for _,t,j in keys for w in ('a','b')}
            check(min(curves.values())>0,'positive amplitudes required')
            yield a,curves


def replay(pig):
    out = {}
    for animal,curves in eligible(pig):
        for slope in SLOPES:
            for p in PCTS:
                for gain,ranges in unions(curves,int(2*F(slope)),int(p)):
                    out[animal,slope,gain,p] = ranges
        if animal=='B416':
            example(curves,out)
    check(len(out)==660 and not any(k[0]=='B422' for k in out),'analysis subset')
    return out


def example(y,out):
    c,cap = F(11,9),F(11,10)
    check(y['b',0,1] > c*max(y['b',0,2],y['b',0,3]),'descending by step 5')
    low = y['a',1,1]/(c*cap*y['a',0,0])
    high = y['b',1,3]/(c*cap*y['b',0,3])
    check(min(low,high)>1 and y['b',1,3]>c*y['b',0,2], 'scale contrast')
    for s in SLOPES:
        n = int(2*F(s))
        (l,h), = out['B416',s,'ten','10']
        left,right = Root(low**2/3**n,n),Root(1/high**2,n)
        check(not (l<left or left<l or h<right or right<h),'B416 endpoints')
        check(not out['B416',s,'fixed','10'],'B416 unit gain')
    for g in (high*cap,F(23,20)):
        scaled = {(w,t,j):v/(g if t else 1) for (w,t,j),v in y.items()}
        spans = dict(unions(scaled,1,10))['fixed']
        check(any(l.r<=1<=h.r for l,h in spans),'B416 unchanged input')


def nested(out):
    for (a,k,g,p),spans in out.items():
        for values,current,idx in ((SLOPES,k,1),(GAINS,g,2),(PCTS,p,3)):
            i = values.index(current)
            if i+1==len(values):
                continue
            key = [a,k,g,p]
            key[idx] = values[i+1]
            larger = out[tuple(key)]
            for l,h in spans:
                check(any(not (l<x or y<h) for x,y in larger),'relaxed set narrowed')


def compare(out,path):
    rows = defaultdict(list)
    with path.open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):
            key = tuple(r[x] for x in ('animal','slope','gain','pct'))
            rows[key].append((int(r['part']),r['q_low'],r['q_high']))
    check(rows.keys()==out.keys(),'unexpected analysis keys')
    for key,spans in out.items():
        given = sorted(rows[key])
        if not spans:
            check(given==[(0,'','')],('infeasible',key,given))
        else:
            check(len(given)==len(spans),('component count',key,given))
            for part,((l,h),(i,x,y)) in enumerate(zip(spans,given),1):
                check(i==part and l.matches(x) and h.matches(y),('endpoint',key,i,x,y))
    print('Matched all 660 cases including every closed interval endpoint.')


def tests():
    # Unit slope, no error. Doubling every measurement between visits
    # forces q>=2; threefold spacing and the within-visit slope force q<=2.
    def samples(ratio):
        return {(w,t,j):F(x)*ratio**t for w in ('a','b') for t in (0,1)
                for j,x in enumerate(LEVELS)}
    def bounds(ratio,k=2):
        return dict(unions(samples(F(ratio)),k,0))
    for ratio in (F(1,3),F(1,2),1,2,3):
        result = bounds(ratio)
        (l,h), = result['fixed']
        check(l.r==ratio**l.d and h.r==ratio**h.d, 'singleton incl. ties')
        (l,h), = result['free']
        check(l.r==F(1,3)**l.d and h.r==3**h.d,'full interval')
    check(not any(bounds(1,1).values()),'within-wave slope failure')
    (l,h), = bounds(2)['ten']
    check(l.r==F(20,11)**l.d and h.r==F(11,5)**h.d,'reciprocal gain')
    check(Root(F(4),2).matches('2.000000000') and
          not Root(2).matches('2.000000001'),'decimal boundary')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pig',type=Path,default=HERE.parent,help='parent data folder')
    parser.add_argument('--ranges',type=Path,default=HERE/'ranges.csv')
    parser.add_argument('--summary-only',action='store_true')
    args = parser.parse_args()
    tests()
    output = replay(args.pig)
    nested(output)
    print('Numbers of disjoint intervals per case',sorted(Counter(map(len,output.values())).items()))
    for s in SLOPES:
        print('slope',s,'10% fixed / ten / free of 11:',
              *(sum(bool(v) for k,v in output.items() if k[1:]==(s,g,'10')) for g in GAINS))
    if not args.summary_only:
        compare(output,args.ranges)
