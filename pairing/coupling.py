"""Exact orientation sensitivity using complete reconstructed bilateral paths."""
from argparse import ArgumentParser
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from typing import NamedTuple

HERE=Path(__file__).resolve().parent
N=132


class Stats(NamedTuple):
    d:int  # eye intervals with vitreous decline
    r:int  # eye intervals with structure rise
    h:int  # both
    a:int  # h minus the coupled count with all structural paths swapped


ZERO=Stats(0,0,0,0)


def join(x,y):
    return Stats(x.d+y.d,x.r+y.r,x.h+y.h,x.a+y.a)


def load(root):
    def read(name):
        with (root/'source'/name).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    indices={r['panel']:r['paths'].split('|') for r in read('readings.csv') if r['nominated']=='1'}
    paths={(r['panel'],int(r['mouse'][1:]),r['path']):tuple(int(r[f'w{i}']) for i in range(1,13))
           for r in read('paths.csv')}
    return [tuple(zip(*(paths[p,m,indices[p][m-1]] for p in ('A3a','A2d')))) for m in range(1,7)]


def splits(n,limit):
    return [(i,n-i) for i in range(limit+1) if 0<=n-i<=limit]


def states(pair,last):
    v,s=pair
    sides=splits(s,3)
    min_end=min(x.count(3) for x in sides)
    return [a+b for a,b in product(splits(v,4),sides)
            if not last or b.count(3)==min_end]


def edge(x,y):
    if any((y[k]-x[k])*(y[k+1]-x[k+1])<0 for k in (0,2)):
        return None
    u,v=x[0]>y[0],x[1]>y[1]
    a,b=y[2]>x[2],y[3]>x[3]
    return Stats(u+v,a+b,u*a+v*b,(u-v)*(a-b))


def local(series):
    # One full prefix per final side allocation and sufficient statistics.
    dp={(x,ZERO):(x,) for x in states(series[0],False)}
    for t,z in enumerate(series[1:],2):
        new={}
        for y in states(z,t==12):
            for (x,count),path in dp.items():
                change=edge(x,y)
                if change is not None:
                    new.setdefault((y,join(count,change)),path+(y,))
        dp=new
    return {q:p for (_,q),p in dp.items()}


def combine(tables):
    row={ZERO:()}
    for tab in tables:
        new={}
        for prefix,p in row.items():
            for item in tab:
                new.setdefault(join(prefix,item),p+(item,))
        row=new
    return row


def pooled(d,r,h,n=N):
    return F(h,d)-F(r-h,n-d)


def paired(z):
    return F(z.a,46-z.d)


def flipped(z,m):
    return Stats(z.d,z.r,z.h-m.a,z.a-2*m.a)


def exchange(paths,i):
    result=paths[:]
    result[i]=tuple((x,y,v,u) for x,y,u,v in paths[i])
    return result


def count(paths):
    total=ZERO
    for p in paths:
        for x,y in zip(p,p[1:]):
            total=join(total,edge(x,y))
    return total


def week_seven(series):
    # Independent feasibility projection. Keep exactly the states reachable
    # from the start at week 7, and from the end at week 8 in reverse.
    def reachable(indices):
        s=states(series[indices[0]],indices[0]==11)
        for k in indices[1:]:
            s=[y for y in states(series[k],False) if any(edge(x,y) is not None for x in s)]
        return s
    early=reachable(range(7))
    late=reachable(range(11,6,-1))
    return {edge(x,y) for x,y in product(early,late) if edge(x,y) is not None}


def verify(series,paths,expected):
    # Independent direct counts rather than a path recurrence.
    assert len(paths)==6 and all(len(p)==12 for p in paths)
    assert sum(p[-1][2:].count(3) for p in paths)==6
    d=r=h=a=k=0
    for mouse,path in zip(series,paths):
        for total,w in zip(mouse,path):
            assert (sum(w[:2]),sum(w[2:]))==total
            assert all(0<=v<=4 for v in w[:2]) and all(0<=v<=3 for v in w[2:])
        for x,y in zip(path,path[1:]):
            for j in (0,2):
                assert (x[j]<=y[j] and x[j+1]<=y[j+1]) or (x[j]>=y[j] and x[j+1]>=y[j+1])
            falls=[j for j in range(2) if x[j]>y[j]]
            rises=[j for j in range(2) if x[j+2]<y[j+2]]
            d+=len(falls)
            r+=len(rises)
            h+=len(set(falls)&set(rises))
            if len(falls)==1:
                k+=1
                j=falls[0]
                a+=int(j in rises)-int((1-j) in rises)
    assert Stats(d,r,h,a)==expected and k==46-d


def main(root,write=False):
    series=load(root)
    assert sum(min(pair.count(3) for pair in splits(p[-1][1],3)) for p in series)==6
    assert sum(x[0]>y[0] for p in series for x,y in zip(p,p[1:]))==23
    # A readable sign reversal requires no search and no dissimilar eye grades.
    def balanced(t):
        return t//2,(t+1)//2
    simple=[[balanced(v)+balanced(s) for v,s in p] for p in series]
    verify(series,simple,Stats(37,31,9,2))
    assert pooled(37,31,9)==F(41,3515)
    for j in (0,4):
        alternate=exchange(simple,j)
        verify(series,alternate,Stats(37,31,8,0))
        assert pooled(37,31,8)==F(-91,3515)
    assert count([p[6:8] for p in simple])==Stats(4,4,1,0)
    print('Balanced start',count(simple),'and one swap M1 or M5',count(alternate))
    tabs=[local(p) for p in series]
    for i,t in enumerate(tabs,1):
        assert max(abs(c.a) for c in t)==1
        assert all(flipped(z,z) in t for z in t)
        print(f'M{i}',len(t), 'local stats. D range',min(x.d for x in t),max(x.d for x in t))
    allstats=combine(tabs)
    print('All',len(allstats),'joint sufficient-statistic tuples.')
    print('D, R, H, A ranges',[(min(t[i] for t in allstats),max(t[i] for t in allstats)) for i in range(4)])
    print('Pooled bounds',min(pooled(*z[:3]) for z in allstats),max(pooled(*z[:3]) for z in allstats))
    print('Paired bounds',min(map(paired,allstats)),max(map(paired,allstats)))
    print('Upper swing one / all orientations',
          max(F(N,z.d*(N-z.d)) for z in allstats),
          max(abs(z.a)*F(N,z.d*(N-z.d)) for z in allstats))
    assert all(24<=z.d<=37 for z in allstats)
    assert {min(pooled(*z[:3]) for z in allstats),max(pooled(*z[:3]) for z in allstats)}=={F(-25,99),F(243,1378)}
    assert {min(map(paired,allstats)),max(map(paired,allstats))}=={F(-6,13),F(6,13)}
    max_flip=max(allstats,key=lambda z:abs(z.a)*F(N,z.d*(N-z.d)))
    allpaths=[tabs[j][k] for j,k in enumerate(allstats[max_flip])]
    verify(series,allpaths,max_flip)
    for j in range(6):
        allpaths=exchange(allpaths,j)
    verify(series,allpaths,flipped(max_flip,max_flip))
    assert abs(max_flip.a)*F(N,max_flip.d*(N-max_flip.d))==F(11,36)
    # Leave swapped mouse out of convolution to retain its local orientation.
    best=None
    for i,t in enumerate(tabs):
        others=combine(tabs[:i]+tabs[i+1:])
        tmp=[]
        for local_key in t:
            if local_key.a!=-1:
                continue
            for other,items in others.items():
                z=join(other,local_key)
                if N*z.h<z.d*z.r<N*(z.h+1):
                    e=flipped(z,local_key)
                    delta=F(N,z.d*(N-z.d))
                    margin=min(z.d*z.r-N*z.h,N*e.h-z.d*z.r)
                    score=(delta,int(z.a==-1),int(z.a==-2),margin,-i)
                    tmp.append((score,items[:i]+(local_key,)+items[i:],z,e))
        result=max(tmp)
        assert result[0][0]==F(11,216)
        original=[tabs[j][k] for j,k in enumerate(result[1])]
        verify(series,original,result[2])
        verify(series,exchange(original,i),result[3])
        print(f'M{i+1} max sign-reversing swing',result[0][0],result[2:])
        if best is None or result[0]>best[0]:
            best=(*result,i)
    score,chosen,before,after,i=best
    actual=[tabs[j][v] for j,v in enumerate(chosen)]
    verify(series,actual,before)
    altered=exchange(actual,i)
    verify(series,altered,after)
    print('Example switch M',i+1,chosen)
    for step in (before,after):
        print(step,'Pooled',pooled(*step[:3]),'Paired',paired(step))
    rows=[['mouse','V_A','V_B','S_A','S_B','d','r','h','a']]
    for j,p in enumerate(actual):
        rows.append([f'M{j+1}',*(''.join(map(str,path)) for path in zip(*p)),*chosen[j]])
    if write:
        with (HERE/'witness.csv').open('w',encoding='utf-8',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(rows)
    else:
        with (HERE/'witness.csv').open(encoding='utf-8',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,row)) for row in rows]
    # Week 7 to 8, jointly attainable over completed paths.
    week=combine([week_seven(p) for p in series])
    print('Week 7 to 8',sorted(week))
    assert set(week)=={Stats(4,3,1,0),Stats(4,4,1,0)}


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,default=HERE.parent)
    parser.add_argument('--write',action='store_true')
    opt=parser.parse_args()
    main(opt.base,opt.write)
