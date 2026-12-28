"""Set-based sensitivity analysis of Shayan 3B/4B. No cross-panel identities."""
from pathlib import Path
from fractions import Fraction as Q
import csv
from functools import lru_cache
from itertools import product
from io import StringIO
from argparse import ArgumentParser

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BARS={'A':'Reg-2.3','B':'Vit_D-15'}
ERG={8:(6493,8822,200,-300),10:(10279,12762,300,-300),12:(14202,16683,100,-300)}
OCT={8:(6925,9295,15,0),12:(6935,9295,20,-10)}
N=10


@lru_cache(None)
def read(file):
    with (ROOT/file).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


@lru_cache(None)
def coords(what,bar,w,second):
    if what=='oct':
        if second:
            pts=[int(r['y_px']) for r in read('thickqa/dots.csv')
                 if r['bar']==str(w)+bar.lower()]
        else:
            pts=[int(r['y']) for r in read('thickness/positions.csv')
                 if (int(r['week']),r['series'])==(w,BARS[bar])]
    elif second:
        (raw,)=[r for r in read('errors/centres.csv')
                if (r['wave'],r['bar'],int(r['week']))==('DA_b',bar,w)]
        pts=[int(raw['y'+str(j)]) for j in range(1,11)]
    else:
        pts=[int(r['y']) for r in read('mouse/marks.csv')
             if (r['figure'],r['series'],int(r['week']))==('4',BARS[bar],w)]
    assert len(pts)==N if what=='erg' else 8<=len(pts)<=N
    return sorted(pts)


@lru_cache(None)
def ranges(what,bar,w,second,pad):
    upper,lower,hi,lo=(OCT if what=='oct' else ERG)[w]
    out=[]
    for y in coords(what,bar,w,second):
        # Tenths of pixels. Check all corners including dots near an end tick.
        pts=[hi-Q((hi-lo)*(10*y+c-upper-a),lower+b-upper-a)
             for a,b,c in product((-10*pad,10*pad),repeat=3)]
        l,h=min(pts),max(pts)
        if what=='erg':
            out.append((-h,-l))  # positive = below week 0
        else:
            out.append((max(0,l,-h),max(abs(l),abs(h))))
    return sorted(out)


def overlap(ns):
    return max(0,sum(ns)-(len(ns)-1)*N)


def up_count(x,y,margin):  # maximum disjoint pairs y > x, or y >= x+margin
    a=sorted(x)
    i=0
    for b in sorted(y):
        if i<len(a) and (b>=a[i]+margin if margin else b>a[i]):
            i+=1
    return i


def change(x,y,margin=0):
    # Lower bound on y minus x being positive. Complete the missing slots
    # unrestricted, allowing them to avoid the event in either direction.
    unpaired=2*N-len(x)-len(y)
    b=sorted(t[0] for t in y)
    a=sorted(t[1] for t in x)
    best=0
    for low in b:
        forced=sum(v>=low for v in b)
        forced-=sum((v+margin>low if margin else v>=low) for v in a)
        best=max(best,forced)
    possible=up_count((v[0] for v in x),(v[1] for v in y),margin)
    return max(0,best-(N-len(x))),min(N,possible+unpaired)


def summaries():
    for bar,r,pad in product(BARS,(0,1),range(5)):
        common=dict(series=BARS[bar],reading=r+1,pixels=pad)
        early,late=(ranges('oct',bar,t,r,pad) for t in (8,12))
        closer=change(late,early)
        u,v,w=(ranges('erg',bar,t,r,pad) for t in (8,10,12))
        for band in (3,4,5,6):
            near=sum(h<=band for l,h in late),sum(l<=band for l,h in late)+N-len(late)
            for weeks,sets in [('8+12',[u,w]),('8+10+12',[u,v,w])]:
                ordered=sorted(l for a in sets for l,h in a)
                floor=ordered[near[0]-1] if near[0] else 0
                for margin in (0,25,50):
                    loss=lambda a:a>=margin if margin else a>0
                    lo=overlap([sum(loss(l) for l,h in a) for a in sets])
                    hi=min(sum(loss(h) for l,h in a) for a in sets)
                    both=overlap([near[0],lo])
                    weak=change(u,w,margin)
                    yield dict(**common,band_um=band,weeks=weeks,loss_uv=margin,
                               in_band_min=near[0],in_band_max=near[1],
                               persistent_min=lo,persistent_max=hi,
                               skipped_min=both,skipped_max=min(near[1],hi),
                               one_link_lost_min=max(0,both-1),
                               animal_min=(both+1)//2,
                               min_pct_persistent_skipped=(str((1000*both//lo)/10) if lo else ''),
                               guaranteed_one_uv=f'{float(max(0,floor)*100//1)/100:.2f}',
                               closer_min=closer[0],closer_max=closer[1],
                               closer_persistent_min=overlap([closer[0],lo]),
                               closer_persistent_max=min(closer[1],hi),
                               further_loss_min=weak[0],further_loss_max=weak[1],
                               closer_further_loss_min=overlap([closer[0],weak[0]]),
                               closer_further_loss_max=min(closer[1],weak[1]))


def main():
    parser=ArgumentParser()
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    rows=list(summaries())
    assert len(rows)==480
    f=StringIO()
    out=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
    path=HERE/'omissions.csv'
    if args.write:
        path.write_text(f.getvalue(),encoding='utf8',newline='\n')
    assert f.getvalue()==path.read_text(encoding='utf8')
    print('PASS 480 Shayan settings, two readings and 0–4 pixel allowances')


if __name__=='__main__':
    main()
