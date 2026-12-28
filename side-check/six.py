"""Exact independent coefficient check of six-mouse scenarios. Offline and aggregate only."""
from collections import defaultdict
from fractions import Fraction
from math import comb
from statistics import mean
import argparse
from pathlib import Path
from side_check import load, require


def fixed(flags):
    # One factor per specimen, choosing none, R or L. Cap at 3 qualifying ratios.
    dp={(0,0,0):1}
    for right,left in flags:
        after=defaultdict(int,dp)
        for (r,l,u),n in dp.items():
            if r+l<6:
                after[r+1,l,min(3,u+right)]+=n
                after[r,l+1,min(3,u+left)]+=n
        dp=after
    out=[]
    for k in (6,0,3):
        den=comb(len(flags),6)*comb(6,k)
        require(den==sum(dp[k,6-k,t] for t in range(4)))
        out.append(Fraction(dp[k,6-k,3],den))
    return out


def replay(source):
    held,_,days,_,_,v=load(source)
    complete={j for j in held if len(v[j])==4}
    for name,r,l in [('scotopic',4,7),('photopic',10,12)]:
        for selection,keys in [('all',held),('common',complete)]:
            byday=defaultdict(list)
            for j in keys:
                if r in v[j] and l in v[j]:
                    a,b=v[j][r],v[j][l]
                    byday[days[j]].append((5*a<=4*b,5*b<=4*a))
            eligible=[lst for lst in byday.values() if len(lst)>=6]
            prob=tuple(round(float(mean(p)),10) for p in zip(*(fixed(lst) for lst in eligible)))
            yield name,selection,len(eligible),sum(map(len,eligible)),prob


EXPECTED=[
    ('scotopic', 'all', 257, 3630, (0.261524103, 0.0607737445, 0.1205099731)),
    ('scotopic', 'common', 254, 3611, (0.2646129703, 0.0614915446, 0.1213427681)),
    ('photopic', 'all', 322, 4265, (0.1181820193, 0.1386210981, 0.1146389535)),
    ('photopic', 'common', 254, 3611, (0.1372970788, 0.1595102912, 0.131249912)),
]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path)
    args=p.parse_args()
    require(fixed([(True,False)]*6)==[1,0,1])
    require(fixed([(True,False)]*3+[(False,True)]*3)==[1,1,Fraction(1,2)])
    require(fixed([(True,False)]*3+[(False,False)]*4)==[Fraction(4,7),0,Fraction(1,35)])
    if args.source:
        require(list(replay(args.source))==EXPECTED)
    print('Condition, pool, dates, specimens, probabilities for 6R, 6L, 3R3L')
    for summary in EXPECTED:
        print(*summary)


if __name__=='__main__':
    main()
