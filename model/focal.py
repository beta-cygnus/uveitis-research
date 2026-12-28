"""Enumeration of a focal interval. Counts describe allocations, never probabilities."""
import argparse
from itertools import product
from collections import Counter
from eyes import trace, split, csvtext, check_or_write, TRACES, CHOICES


def possibilities(w, reading, s_cap):
    """Vitreous, structural, and retinal ocular allocations in fixed eye order."""
    k = w-1
    v, s, r = (trace(4, 'A3a'), trace(4, 'A2d'), trace(4, 'A3b', reading))
    for a,b,c,d,e,f in product(split(v[k],4),split(v[k+1],4),split(s[k],s_cap),
                              split(s[k+1],s_cap),split(r[k],4),split(r[k+1],4)):
        yield a,b,c,d,e,f


def delta(a,b):
    return tuple(q-p for p,q in zip(a,b))


def mask(v0,v1,x0,x1,k,cap):
    """Strict explanation with no new concealment, holding a grade level unchanged."""
    return all(d==0 or (0 < d <= cap and v0[i] >= k and v1[i]<v0[i])
               for i,d in enumerate(delta(x0,x1)))


def evaluate(items, cut, cap, exclude):
    count=Counter()
    for a,b,c,d,e,f in items:
        V,S,R=[delta(x,y) for x,y in ((a,b),(c,d),(e,f))]
        if exclude and any(x*y<0 for x,y in (V,S,R)):
            continue
        count['all']+=1
        sm,rm=mask(a,b,c,d,cut,cap),mask(a,b,e,f,cut,cap)
        seeing=tuple(a[i]>=cut and V[i]<0 for i in (0,1))
        count['S_alone']+=sm
        count['R_alone']+=rm
        count['two_flat']+=sm and rm
        count['same_offset']+=sm and rm and S==R
        count['both_sides_needed']+=sm and rm and all(max(S[i],R[i])>0 for i in (0,1))
        count['S_same_eye']+=any(S[i]>0 and V[i]<0 for i in (0,1))
        count['R_same_eye']+=any(R[i]>0 and V[i]<0 for i in (0,1))
        count['same_eye_both_rises']+=any(S[i]>0 and R[i]>0 and V[i]<0 for i in (0,1))
        count['S_resists']+=any(S[i]>0 and V[i]<0 and (S[i]>cap or not seeing[i]) for i in (0,1))
        count['R_resists']+=any(R[i]>0 and V[i]<0 and (R[i]>cap or not seeing[i]) for i in (0,1))
    return dict(count)


def run():
    table=[]
    # The retinal layer score at week 9 is 7 or 8 across the possible readings.
    # Do not count duplicate paths as repetitions.
    for w in (7,9):
        uniq={}
        for n in sorted(r for (p,r) in CHOICES if p=='A3b'):
            pair=trace(4,'A3b',n)[w-1:w+1]
            uniq[pair]=n
        for (r0,r1),reading in sorted(uniq.items()):
            for s_cap in (3,4):
                items=list(possibilities(w,reading,s_cap))
                for cut,cap,exclude in product(range(1,5),range(3),(0,1)):
                    table.append(dict(start=w,r0=r0,r1=r1,s_cap=s_cap,cut=cut,cap=cap,
                                      exclude_offsets=exclude,**evaluate(items,cut,cap,exclude)))
    # Dedicated list omits the OCT endpoint to avoid counting repeated S allocations.
    pairs=sorted({z[:4] for z in possibilities(7,10,3)})
    out=[]
    for a,b,c,d in pairs:
        S=delta(c,d)
        idx=0 if S[0]>0 else 1
        assert S[idx]>0 and S[1-idx]<=0 and b[idx]<a[idx]
        out.append(dict(v0L=a[0],v0R=a[1],v1L=b[0],v1R=b[1],s0L=c[0],s0R=c[1],
                        s1L=d[0],s1R=d[1],rising_side='LR'[idx],
                        rise=S[idx],fall_on_same_side=a[idx]-b[idx],
                        threshold_for_rising_side=a[idx],
                        can_flat_both_cut2_cap1=int(mask(a,b,c,d,2,1))))
    return {'focal.csv':csvtext(table),'m4.csv':csvtext(out)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    check_or_write(run(),p.parse_args().write)
