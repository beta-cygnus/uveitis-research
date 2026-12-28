"""Within-eye repeat perturbations. Each target compared with unmodified repeats."""
import argparse
import csv
import io
from fractions import Fraction as F
from itertools import product, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
WAVES=('DA10_b','PhNR_B')
LOSSES=(0,10,20,25,35,50)


def ratios(wave,source):
    with (HERE.parent/'tang'/(source+'.csv')).open(encoding='ascii') as f:
        rows=[r for r in csv.DictReader(f) if r['wave']==wave]
    if source=='ranks':
        v=[tuple(F(r[k]) for k in ('r_lo','r','r_hi')) for r in rows]
        assert all(x<=y for col in zip(*v) for x,y in zip(col,col[1:]))
    else:
        v=[(F(r['s2_lo'])/F(r['s1_hi']), F(r['s2'])/F(r['s1']),
            F(r['s2_hi'])/F(r['s1_lo'])) for r in rows]
    assert all(0<a<=b<=c for a,b,c in v)
    assert len(v)==25-int((source,wave)==('pairs','DA10_b'))
    return v


def fixed(v, c, rule):
    # A separate unknown ratio in each box. Count new flags on the paired
    # contrast for each ratio, not by subtracting unrelated extreme counts.
    passes=(lambda z:z<=F(4,5)) if rule=='screen' else (lambda z:z<F(9,11))
    k=F(4,5) if rule=='screen' else F(9,11)
    flags=[sum(passes(c*x[j]) for x in v) for j in (2,1,0)]
    new=[0,0,0]
    for l,m,h in v:
        new[0]+=int(not passes(l) and passes(c*h))
        new[1]+=int(not passes(m) and passes(c*m))
        if c<1:
            new[2]+=int(h>k and c*l<=k if rule=='screen' else h>=k and c*l<k)
    return flags+new


def rank_envelopes(v,c):
    """Joint bounds. Pick identities for the two lowest original ratios.

    If the original second statistic is t>0 and c<1, subject i is flagged iff
    c*r_i<t. Before perturbation, if the third value equals t only those
    strictly below t flag. Otherwise the two lowest flag. The remaining
    intervals can be chosen freely above t, or with one more value at t.
    """
    n=len(v)
    lower=sorted(r[0] for r in v)[1]
    upper=sorted(r[2] for r in v)[1]
    cuts=sorted({x*s for a,m,b in v for x in (a,b) for s in (c,1)
                 if lower<=x*s<=upper})
    points=cuts+[(a+b)/2 for a,b in zip(cuts,cuts[1:])]
    for t in points:
        # First two in increasing order, with ties allowed.
        for i,j in permutations(range(n),2):
            if v[i][0]>t or not v[j][0]<=t<=v[j][2]:
                continue
            rest=[z for k,z in enumerate(v) if k!=i and k!=j]
            if any(h<t for l,m,h in rest):
                continue
            few=sum(c*h<t for l,m,h in rest)
            many=sum(c*max(l,t)<t for l,m,h in rest)
            if all(h>t for l,m,h in rest):
                if c==1:
                    yield 2,0
                else:
                    for m in {few,many}:
                        yield 2+m,m
            if any(l<=t for l,m,h in rest):
                for old,allowed in [(1,v[i][0]<t),(0,v[i][2]>=t)]:
                    if not allowed:
                        continue
                    if c==1:
                        yield old,0
                    else:
                        for m in {max(1,few),many}:
                            yield 2+m,2+m-old


def ranked(v,c):
    assert len(v)==25
    vals=[m for _,m,_ in v]
    def flagged(scale):
        return {i for i,x in enumerate(vals)
                if scale*x < sorted(vals[:i]+vals[i+1:])[1]}
    after=flagged(c)
    add=after-flagged(1)
    extreme=list(rank_envelopes(v,c))
    return [stat for k,mid in enumerate((len(after),len(add)))
            for stat in (min(r[k] for r in extreme),mid,max(r[k] for r in extreme))]


def records():
    for wave,source in product(WAVES,['ranks','pairs']):
        v=ratios(wave,source)
        for rule in ('screen','tolerance','rank'):
            if rule=='rank' and len(v)!=25:
                continue
            for drop in LOSSES:
                c=F(100-drop,100)
                s=ranked(v,c) if rule=='rank' else fixed(v,c,rule)
                assert 0<=s[0]<=s[1]<=s[2]<=len(v) and 0<=s[3]<=s[4]<=s[5]<=s[2]
                yield (wave,source,rule,drop,len(v),*s)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    a=ap.parse_args()
    rows=list(records())
    assert len(rows)==66
    f=io.StringIO()
    wr=csv.writer(f,lineterminator='\n')
    wr.writerow('wave source rule loss_pct n flag_lo flag_center flag_hi new_lo new_center new_hi'.split())
    wr.writerows(rows)
    path=HERE/'flags.csv'
    if a.write:
        path.write_text(f.getvalue(),encoding='ascii',newline='\n')
    assert path.read_text(encoding='ascii')==f.getvalue()
    print('PASS 66 paired repeat contrasts with joint uncertainty ranges')


if __name__=='__main__':
    main()
