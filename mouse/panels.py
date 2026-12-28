"""Recheck published fundus and DA b-wave panels. Optional local image replay only."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
from itertools import product
import io
from math import ceil
from pathlib import Path
from statistics import mean
import means

HERE=Path(__file__).resolve().parent
DIGESTS={2:'d1ba363f436375147bbceb64f243f1e48ff297d58a5141911125f66e173fc8de',
         3:'9509a4759a60babcce331288aa4d2b93684d3c2a751c4c3c0df749ab64f60beb',
         4:'fe67b6e07e806997a9c54efa42165469b8fa474f94e80e73630ccfae23cee2a4'}
KEYS=('Reg-2.3','Vit_D-15')
WEEKS=(8,10,12)
# left and right centers, vertical search limits, zero, y-pixels per grade or µV
PANELS={(2,8):(652,770,756,962,951,62),
        (2,10):(1017,1135,721,967,958,56.5),
        (2,12):(1394,1513,721,968,958,56.5),
        (4,8):(844,966,654,860,742.5,233/500),
        (4,10):(844,966,1063,1258,1152,248/600),
        (4,12):(844,966,1436,1628,1482.5,248.5/400)}

def locate(pix,x0,top,bot,threshold):
    disk=[(i,j) for i,j in product(range(-4,5),repeat=2) if i*i+j*j<=16]
    candidates=[]
    for y in range(top,bot+1):
        for x in range(x0-37,x0+38):
            if pix[x,y][0]>=60:
                continue
            score=sum(min(138,pix[x+i,y+j][0]) for i,j in disk)/len(disk)
            if score<threshold:
                candidates.append((round(score,1),x,y))
    found=[]
    for _,x,y in sorted(candidates):
        if all((x-i)**2+(y-j)**2>=64 for i,j in found):
            found.append((x,y))
    return sorted(found,key=lambda p:(p[1],p[0]))

def extract(directory):
    from PIL import Image
    rows=[]
    for n,digest in DIGESTS.items():
        raw=(directory/f'fig{n}.webp').read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:
            raise ValueError(f'Different version of figure {n}')
        pix=Image.open(io.BytesIO(raw)).convert('RGB').load()
        if n in (2,3):
            # Independent red line markers, Reg series weeks 8/10/12
            refs={2:((272,816),(319,762),(367,741)),3:((276,766),(322,732),(368,732))}
            for x,y in refs[n]:
                mid=mean(j for i in range(x-4,x+5) for j in range(y-6,y+7)
                         if pix[i,j][0]>160 and pix[i,j][1]<96)
                if abs(mid-y)>1:
                    raise ValueError('Red line marker changed')
        if n==3:
            continue
        if n==4:
            # Width of the two visible cap rows outside the overlaid dots.
            for center in (1525,1557):
                yy=min(range(center-3,center+4),key=lambda j:
                       sum(pix[i,j][0] for i in (*range(824,840),*range(850,865))))
                if yy!=center:
                    raise ValueError('Cap position changed')
        for t in WEEKS:
            a,b,c,d,_,_=PANELS[n,t]
            for label,x0 in zip(KEYS,(a,b)):
                marks=locate(pix,x0,c,d,22)
                if len(marks)!=10 or marks!=locate(pix,x0,c,d,15) or marks!=locate(pix,x0,c,d,25):
                    raise ValueError('Ambiguous disk count')
                rows.extend((n,t,label,x,y) for x,y in marks)
    return rows

def bilateral(values):
    # Enumerate the 9!! within-visit partitions as multisets only.
    if not values:
        yield ()
        return
    for j in range(1,len(values)):
        for rest in bilateral(values[1:j]+values[j+1:]):
            yield tuple(sorted(((values[0]+values[j])/2,)+rest))

def options(values,n):
    return {tuple(sorted(values))} if n==10 else set(bilateral(values))

def negative(values,n,r):
    # y increases downwards. Both the center and common zero may move by r.
    parts=options(values,n)
    return (min(sum(v>2*r for v in s) for s in parts),
            max(sum(v>-2*r for v in s) for s in parts))

def wins(high,low,equal=False):
    # Match the smallest available value that can beat each sorted opponent.
    i=0
    for h in high:
        if h>low[i] or (equal and h==low[i]):
            i+=1
    return i

def increase(a,b,n,ties):
    pairs=list(product(options(a,n),options(b,n)))
    return n-max(wins(x,y,True) for x,y in pairs), max(wins(y,x,ties) for x,y in pairs)

def read_marks():
    with (HERE/'marks.csv').open(encoding='ascii') as fp:
        rows=list(csv.reader(fp))[1:]
    return [(int(f),int(t),s,int(x),int(y)) for f,t,s,x,y in rows]

def values(rows,f,t,s):
    _,_,_,_,zero,scale=PANELS[f,t]
    offsets=[y-zero for n,w,k,x,y in rows if (n,w,k)==(f,t,s)]
    if len(offsets)!=10:
        raise ValueError('Expect 10 dots in each panel')
    if f==4:
        return offsets
    codes=[round(-v/scale) for v in offsets]
    if any(not 0<=c<=4 or abs(v+c*scale)>2 for c,v in zip(codes,offsets)):
        raise ValueError('Check grade assignment')
    return codes

def stats(rows):
    data=means.read_means()
    for s in KEYS:
        a,b=(values(rows,2,t,s) for t in (8,12))
        for n in (10,5):
            _,octpos=means.grades(n,data[s,8][1],data[s,12][1],F())
            _,txtpos=means.grades(n,data[s,8][0],data[s,12][0],F())
            minchange=n*(data[s,12][0]-data[s,8][0]-2*means.R)
            text_rise=(ceil(minchange/4),n)
            opts=options(b,n)
            positive=(min(sum(v>0 for v in h) for h in opts),max(sum(v>0 for v in h) for h in opts))
            for r in (1,2,3):
                low=[negative(values(rows,4,t,s),n,r) for t in WEEKS]
                end=low[-1]
                twice=means.joint(n,low[0],low[-1])
                three=means.joint(n,*low)
                out={'low8':low[0],'low10':low[1],'low12':end,
                     'low8_12':twice,'low8_10_12':three,
                     'f12plot_positive':positive,
                     'text_f12_positive':txtpos,
                     'text_f_rise_low8_12':means.joint(n,text_rise,twice),
                     'plot_f12_and_low12':means.joint(n,positive,end),
                     'text_f12_and_low12':means.joint(n,txtpos,end),
                     'plot_f12_and_oct12_and_low12':means.joint(n,positive,octpos,end),
                     'text_f12_and_oct12_and_low12':means.joint(n,txtpos,octpos,end),
                     'plot_f12_and_oct12_and_low8_12':means.joint(n,positive,octpos,twice),
                     'text_f12_and_oct12_and_low8_12':means.joint(n,txtpos,octpos,twice)}
                for name,x,y in [('rise',a,b),('fall',b,a)]:
                    for ties in (False,True):
                        ev='f_'+name+('_ties' if ties else '')
                        bounds=increase(x,y,n,ties)
                        out[ev]=bounds
                        out[ev+'_low8_12']=means.joint(n,bounds,twice)
                        out[ev+'_low8_10_12']=means.joint(n,bounds,three)
                for k,(lo,hi) in out.items():
                    yield s,n,r,k,lo,hi

def check(dots):
    # Validate calibration against reported ERG changes, never against IDs.
    data=means.read_means()
    displayed={(s,t):mean(values(dots,2,t,s)) for s,t in product(KEYS,WEEKS)}
    if displayed!={(k,w):v for k,seq in zip(KEYS,[(2,2.8,3.1),(.5,.7,1.1)])
                   for w,v in zip(WEEKS,seq)}:
        raise ValueError('Check overprinted marks')
    for s,t in data:
        *_,scale=PANELS[4,t]
        if abs(-mean(values(dots,4,t,s))/scale-data[s,t][2])>1:
            raise ValueError('ERG scale check failed')
    # Upper reading allows both cap and both calibration rows to move by 2px.
    upper=(1557-1525+4)*400/(2*(248.5-4))
    if upper**2>=94.05**2/6:
        raise ValueError('Zero-overlap SEM condition unresolved')
    return upper

def table(header,rows):
    stream=io.StringIO()
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(header.split())
    writer.writerows(rows)
    return stream.getvalue()

def verify(name,text,write):
    path=HERE/name
    if write:
        path.write_bytes(text.encode('ascii'))
    if path.read_text(encoding='ascii')!=text:
        raise ValueError('Changed '+name)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--figures',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    dots=extract(args.figures) if args.figures else read_marks()
    verify('marks.csv',table('figure week series x y',dots),args.write and args.figures)
    summary=list(stats(dots))
    verify('panel_bounds.csv',table('series n radius event min max',summary),args.write)
    print(len(dots),'visible dots,',len(summary),'conditional count enclosures')
    print('Figure 2 Reg means',*[mean(values(dots,2,t,KEYS[0])) for t in WEEKS])
    print(f'Figure 4 Reg week 12 upper cap-based SEM reading {check(dots):.4f} uV')
