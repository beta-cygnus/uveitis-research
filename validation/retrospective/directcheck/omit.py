"""Independent two-arm deletion witnesses and a week-10 exclusion for Fig. 4B."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
from math import sqrt
from pathlib import Path
from statistics import mean

WEEKS = (8,10,12)
# Endpoints as y pixels then their voltage labels. D and L indicate adaptation.
AXIS = {
    (8,'D'): ('649.3','882.2',200,-300), (8,'L'): ('655.9','883.7',50,-150),
    (10,'D'): ('1027.9','1276.2',300,-300), (10,'L'): ('1027.9','1276.2',100,-100),
    (12,'D'): ('1420.2','1668.3',100,-300), (12,'L'): ('1420.2','1668.3',50,-150),
}
CELLS = ('DA','DB','LA','LB')  # second letter is bar A (Reg) or B (Vit)


def need(ok,label):
    if not ok:
        raise ArithmeticError(label)


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def load(root):
    bars={}
    for r in read(root/'errors/centres.csv'):
        if r['wave'] not in ('DA_b','LA_b'):
            continue
        key=(int(r['week']),r['wave'][0]+r['bar'])
        dots=tuple(F(r['y'+str(i)]) for i in range(1,11))
        need(tuple(sorted(dots))==dots and key not in bars,'Sorted markers')
        bars[key]=dots,F(r['top']),F(r['bottom']),F(r['zero'])
    printed={(int(r['week']),'A' if r['series']=='Reg-2.3' else 'B'):F(r['da_b_change_uv'])
             for r in read(root/'mouse/means.csv')}
    need(len(bars)==12 and set(printed)=={(w,g) for w in (8,12) for g in 'AB'},'Inputs')
    dark={ (int(r['week']),r['bar']):tuple(F(r['y'+str(i)]) for i in range(1,11))
           for r in read(root/'validation/next/shayan/marks.csv') if r['wave']=='b'}
    return bars,printed,dark


def calibration(path):
    from PIL import Image
    need(sha256(path.read_bytes()).hexdigest() ==
         'fe67b6e07e806997a9c54efa42165469b8fa474f94e80e73630ccfae23cee2a4','Figure digest')
    with Image.open(path) as im:
        need(im.size==(1600,1708) and im.mode=='RGB','Native figure')
        for (w,q),(a,b,hi,lo) in AXIS.items():
            x0=755 if q=='D' else 1297
            centers=[]
            for raw in (a,b):
                y0=round(F(raw))
                darkness={y:sum(765-sum(im.getpixel((x,y))) for x in range(x0,x0+7))
                          for y in range(y0-3,y0+4)}
                center=F(sum(k*v for k,v in darkness.items()),sum(darkness.values()))
                need(abs(center-F(raw)) < F('0.3'),'Axis centroid')
                centers.append(round(float(center),3))
            print('Pixel centroid',w,q,*centers)


def sign(cell):
    # Positive coefficient of y after reversing the voltage axis.
    return 1 if cell in ('DA','LB') else -1


def extreme(y,s):
    return mean(y[:8] if s==1 else y[2:])


def floor(bars,w,e,drop):
    """A relaxed bound, allowing the dropped eye pairs to differ across plots."""
    total=F(0)
    for q in 'DL':
        t,z,hi,lo=map(F,AXIS[w,q])
        gap=F(0)
        for arm in 'AB':
            cell=q+arm
            s=sign(cell)
            y=bars[w,cell][0]
            gap+=s*(extreme(y,s) if arm in drop else mean(y))-e
        total+=min(gap*(hi-lo)/(z-t+v) for v in (-2*e,2*e))
    return total


def week10(bars):
    """Exclude a reversal at two pixels, even dropping the most favorable pairs."""
    e=2
    y,top,bot,_=bars[10,'DA']
    # Any omitted bilateral mean is <= mu + 4*SEM. Both caps limit SEM.
    max_sem=(bot-top)/2+e
    need(mean(y[-2:])-e > bot+e+3*max_sem,'Largest pair impossible')
    rmin=(sum(y)-y[-1]-y[-3])/8-e
    y,top,bot,_=bars[10,'DB']
    other=(sum(y)-y[0]-y[2])/8+e
    # When the first two dots are omitted, at least one retained pair must
    # be from dots 3..7. Its largest allowed y mean is 1151 pixels.
    pair_max=mean(y[5:7])+e
    pivot=F(1164)
    need(other<pivot and pair_max<pivot,'Low pair and alternate omissions')
    max_sem=(bot-top)/2+e
    vmax=max(pivot,bot+e-(pivot-pair_max)**2/(40*max_sem))
    dark=rmin-vmax
    light=extreme(bars[10,'LA'][0],-1)-extreme(bars[10,'LB'][0],1)+2*e
    need(dark>0 and light>0,'Gap signs')
    def scale(q,bias):
        t,z,hi,lo=map(F,AXIS[10,q])
        return (hi-lo)/(z-t+bias)
    bound=dark*scale('D',2*e)-light*scale('L',-2*e)
    need(bound==F(7362925,18491067),'Week 10 exclusion')
    return bound


def witness(bars,printed,dark,w,e):
    before=after=F(0)
    largest=0.0
    for cell in CELLS:
        q,g=cell
        y,cap_top,cap_bot,zero=bars[w,cell]
        t,z,hi,lo=map(F,AXIS[w,q])
        move=F('0.3') if (w,q)==(8,'D') else F(0)
        t,z=t+move,z+move
        k=(hi-lo)/(z-t)
        need(abs(move)<e and abs(t+hi/k-zero)<1,'Endpoint or zero')
        # Slot zero is always removed. Across all plots the other four
        # slots can be assigned the same anonymous mouse labels in order.
        s=sign(cell)
        idx=(8,9) if s==1 else (0,1)
        others=[i for i in range(10) if i not in idx]
        pairs=[idx]+list(zip(others[:4],others[:3:-1]))
        if w==10:
            if e==2:  # non-vacuous feasible example with the original markers
                pairs=[[(7,9),(0,8),(1,6),(2,5),(3,4)],
                       [(0,1),(2,9),(3,8),(4,7),(5,6)],
                       [(0,1),(2,8),(3,9),(4,5),(6,7)],
                       [(8,9),(0,7),(1,2),(3,4),(5,6)]][CELLS.index(cell)]
                delta=F(0)
            else:
                offsets=('0.1','1.2','1.2','0.1') if e==3 else ('-0.7','1.8','0.5','-0.5')
                delta=F(offsets[CELLS.index(cell)])
        elif q=='D':
            delta=t+(hi-printed[w,g])/k-mean(y)
        else:
            delta=-s*F('0.6')
        shifts=[delta]*5
        if (w,cell)==(8,'DA'):
            shifts=[delta-F('0.5')]+[delta+F('0.125')]*4
        need(sorted(i for p in pairs for i in p)==list(range(10)),'Ten marker accounting')
        means=[]
        for p,d in zip(pairs,shifts):
            need(abs(d)<e and all(t<y[i]+d<z for i in p),'Marker bounds')
            if q=='D':
                need(all(abs(y[i]+d-dark[w,g][i])<e for i in p),'Other dark reading')
            means.append(mean(y[i]+d for i in p))
        mu=mean(means)
        var=sum((m-mu)**2 for m in means)/20
        width=(cap_bot-cap_top)/2
        diff=abs(mu-(cap_top+cap_bot)/2)
        room=e-diff
        need(0<room<width and (width-room)**2<var<(width+room)**2,'Bilateral SEM caps')
        measured=hi-k*(mu-t)
        if w!=10 and q=='D':
            need(measured==printed[w,g],'Printed dark mean')
        before-=s*measured
        after-=s*(hi-k*(mean(means[1:])-t))
        largest=max(largest,float(diff)+abs(sqrt(var)-float(width)))
    need(before>0 and ((after>0) if (w,e)==(10,2) else (after<0)),'Deletion direction')
    print('Witness',w,e,*[round(float(x),6) for x in (before,after,largest)])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3])
    parser.add_argument('--figure',type=Path)
    args=parser.parse_args()
    if args.figure:
        calibration(args.figure)
    bars,printed,dark=load(args.root)
    for w in WEEKS:
        values=[floor(bars,w,4,mask) for mask in ('','A','B')]
        need(min(values)>0,'Single omission')
        print('At four pixels, lower bounds full, Reg only, Vit only',w,
              *[round(float(v),6) for v in values])
    print('Two-pixel week-10 lower bound',float(week10(bars)))
    for w,e in [(8,2),(10,2),(10,3),(10,4),(12,2)]:
        witness(bars,printed,dark,w,e)


if __name__=='__main__':
    main()
