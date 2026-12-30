"""Minimum pooled rank sum needed to change each conditional Kiel conclusion."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb
from oct_counts import HIST, PAIRS, T6, possible_twice_sum


def need(value):
    if not value:
        raise ArithmeticError("Unexpected rank sensitivity")


def bounds():
    daily=[sum((Counter(group) for group in d),Counter()) for d in HIST]
    pool=sum(daily,Counter())
    def r(a):
        return 2*sum(n for z,n in pool.items() if z<a)+1+pool[a]
    need(sum(r(a) for a in pool.elements())==2*6328)
    pairs=list(Counter(PAIRS).elements())
    absent=daily[3]-Counter(a for a,b,h in pairs)
    a13=[r(a) for a,b,h in pairs]+[r(a) for a in absent.elements()]
    a18=[r(b) for a,b,h in pairs]
    # For each late assignment the objective is independent of day 10's
    # chosen identities. Its lowest 3 scores supply an attainable minimum.
    d10=sum(sorted(map(r,daily[2].elements()))[:T6[2][2]])
    minima={k:{} for k in ('persistent','with_fall','also_gain')}
    n=0
    for y in combinations(range(len(a13)),T6[3][2]):
        ty=d10+sum(a13[j] for j in y)
        for z in combinations(range(len(a18)),T6[4][2]):
            n+=1
            cost=ty+sum(a18[j] for j in z)
            common=[pairs[i] for i in z if i in y]
            vals=(len(common),sum(h for a,b,h in common),sum(h and b>a for a,b,h in common))
            for cache,c in zip(minima.values(),vals):
                cache[c]=min(cache.get(c,cost),cost)
    need(n==8400 and n*comb(24,3)==17001600)
    need(minima=={'persistent':{2:524,3:478,4:470},
                   'with_fall':{0:544,1:478,2:470,3:473,4:499},
                   'also_gain':{0:478,1:470,2:473,3:499}})
    # Alternative assignments keep OCT 0 on fundus 0, the 8 day-10
    # matches do not intersect the three lowest day-10 acuity positions.
    need(all(x>122 for x in HIST[2][0]))
    zero=sum(r(x)*count for group in HIST for x,count in group[0].items())
    need(zero==10396)
    for k,s in minima.items():
        print(k,'count and minimum rank sum',sorted((v,w/2) for v,w in s.items()))
    for x in (470,473,478):
        y=12656-zero-x
        print('OCT 2 mean, corresponding OCT 1 mean',float(F(x,42)),float(F(y,38)))
    return minima


def check():
    out=bounds()
    need(possible_twice_sum(21,1119)==[470])
    need(possible_twice_sum(19,4711)==[1790])
    # The 13th day has 16 eyes, 8 return. Use only the accompanying prose
    # 12 as a stress case and abandon the pooled rank/count condition.
    need(max(0,12+4-16)==0 and 3+12+4!=21)
    # If 21 is retained and two extra OCT-2 counts are transferred to day 10,
    # minima by day already exceed the published sum. This is a stress case.
    daily=[sum((Counter(h) for h in day),Counter()) for day in HIST]
    pool=sum(daily,Counter())
    def score(z):
        return F(1+pool[z]+2*sum(n for a,n in pool.items() if a<z),2)
    best=sum(sum(sorted(score(v) for v in d.elements())[:k])
             for k,d in zip((5,12,4),daily[2:]))
    need(best==256)
    print('PASS triplet scenarios and alternate count stress')


if __name__=='__main__':
    check()
