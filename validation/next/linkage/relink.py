"""Remove and restore published animal/eye labels as a diagnostic only."""
from collections import Counter
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import permutations, product
from pathlib import Path
from argparse import ArgumentParser
from math import factorial

HERE=Path(__file__).resolve().parent


def read(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def scores(left,right,rule):
    """Keep whole later profiles together. Compute cost of a hypothetical link."""
    if rule.startswith('step'):
        j=int(rule[-1])-1
        return int(5*right[j]<=4*left[j])
    if rule=='any20':
        return int(any(5*y<=4*x for x,y in zip(left,right)))
    if rule=='both20':
        return int(any(5*y<=4*x for x,y in zip(left,right)) and
                   any(5*y>=6*x for x,y in zip(left,right)))
    if rule=='opposite':
        return int(any(y<x for x,y in zip(left,right)) and any(y>x for x,y in zip(left,right)))
    raise ValueError(rule)


def counts(cost,batch):
    # Bit k in mask: later record already assigned. Each forced early
    # position consumes one eligible unused later profile.
    states={0:Counter({0:1})}
    for i,a in enumerate(batch):
        next_states={}
        for mask,prev in states.items():
            for j,b in enumerate(batch):
                if a!=b or mask&(1<<j):
                    continue
                dst=next_states.setdefault(mask|(1<<j),Counter())
                for number,n in prev.items():
                    dst[number+cost[i][j]]+=n
        states=next_states
    return states[(1<<len(batch))-1]


def exhaustive(cost,batch):
    out=Counter({0:1})
    for group in sorted(set(batch)):
        inds=[i for i,g in enumerate(batch) if g==group]
        sub=Counter(sum(cost[i][j] for i,j in zip(inds,order)) for order in permutations(inds))
        result=Counter()
        for u,n in out.items():
            for v,m in sub.items():
                result[u+v]+=n*m
        out=result
    return out


def rows():
    p=HERE.parent/'pig'
    b={(r['animal'],r['visit'],int(r['step'])):F(r['b_uv']) for r in read(p/'printed.csv')
       if r['adapt']=='DA' and r['eye']=='OD'}
    batch={r['animal']:r['path'].split('/')[0] for r in read(p/'reports.csv')}
    assert len(b)==144 and Counter(batch.values()).most_common()[0][1]==4
    for first in (1,3):
        animals=sorted(key for key in batch if first==1 or key!='B422')
        vals=lambda a,t:[b[a,t,j] for j in range(first,7)]
        early=[vals(a,'base') for a in animals]
        late=[vals(a,'later') for a in animals]
        n=len(animals)
        for rule in ['step1','step'+str(7-first),'any20','both20','opposite']:
            cost=[[scores(a,c,rule) for c in late] for a in early]
            correct=sum(cost[i][i] for i in range(n))
            label='step'+str((first-1)+int(rule[-1])) if rule.startswith('step') else rule
            for assumption,groups in [('within_folder',[batch[a] for a in animals]),
                                      ('unrestricted',['*']*n)]:
                hist=counts(cost,groups)
                total=sum(hist.values())
                if assumption=='within_folder':
                    assert hist==exhaustive(cost,groups)
                else:
                    assert total==factorial(n)
                assert correct in hist
                yield dict(first_step=first,n=n,endpoint=label,links=assumption,
                           labelled=correct,minimum=min(hist),maximum=max(hist),
                           possible_joins=total,joins_matching_total=hist[correct])


def primate():
    rec=read(HERE.parents[2]/'adjacent'/'eyes.csv')
    assert len(rec)==4 and len({(r['animal'],r['eye']) for r in rec})==4
    thickness=[int(r['w10'])-int(r['w0']) for r in rec]
    assert all(abs(z)>4 for z in thickness)
    for w in ('b','f'):
        delta=[F(r[w+'10'])-F(r[w+'0']) for r in rec]
        for r,d in zip(rec,delta):
            # In one flicker pair 118 to 118 is a tie. It still does not
            # oppose the increasing thickness in the actual labelled eye.
            i=rec.index(r)
            assert all((thickness[i]*(F(r[w+'10'+k])-F(r[w+'0'+j]))<0)
                       ==(thickness[i]*d<0) for j,k in product('ab',repeat=2))
        cost=[[int(x*y<0) for y in delta] for x in thickness]
        right=sum(cost[i][i] for i in range(4))
        assert right==2
        for label,batch in [('same_animal',[r['animal'] for r in rec]),('unrestricted',['*']*4)]:
            dist=counts(cost,batch)
            assert dist==exhaustive(cost,batch)
            yield dict(endpoint=w,links=label,labelled=right,minimum=min(dist),maximum=max(dist),
                       possible_joins=sum(dist.values()),joins_matching_total=dist[right])


def run():
    ap=ArgumentParser()
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    for name,table in [('hidden.csv',list(rows())),('sourd.csv',list(primate()))]:
        f=StringIO()
        w=csv.DictWriter(f,list(table[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(table)
        if args.write:
            (HERE/name).write_text(f.getvalue(),encoding='ascii',newline='\n')
        assert (HERE/name).read_text(encoding='ascii')==f.getvalue()
    # Check all 3x3 binary edge patterns against direct enumeration.
    for pattern in product((0,1),repeat=9):
        cost=[pattern[j:j+3] for j in (0,3,6)]
        assert counts(cost,[0]*3)==exhaustive(cost,[0]*3)
    print('PASS whole profiles, 512 exhaustive cost checks and four primate eye links')


if __name__=='__main__':
    run()
