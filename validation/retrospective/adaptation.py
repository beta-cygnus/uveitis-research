"""Re-read the two b-wave group contrasts, sharing tick calibration within each chart."""
from csv import DictReader
from hashlib import sha256
from pathlib import Path
from argparse import ArgumentParser
from fractions import Fraction as F
from statistics import mean
from itertools import product
from functools import lru_cache
from assignment import need, HERE, ROOT

WEEKS=(8,10,12)
PANELS={'DA':[(200,-300,'649.3','882.2'),(300,-300,'1027.9','1276.2'),
              (100,-300,'1420.2','1668.3')],
        'LA':[(50,-150,'655.9','883.7'),(100,-100,'1027.9','1276.2'),
              (50,-150,'1420.2','1668.3')]}
ARMS=('A','B')
WEBP='fe67b6e07e806997a9c54efa42165469b8fa474f94e80e73630ccfae23cee2a4'


def read(file):
    with file.open(encoding='utf-8-sig',newline='') as f:
        return list(DictReader(f))


def sources():
    series={(int(r['week']),r['wave'][:2],r['bar']):r
            for r in read(ROOT/'errors/centres.csv') if r['wave'].endswith('_b')}
    m={(int(r['week']),'A' if r['series']=='Reg-2.3' else 'B'):F(r['da_b_change_uv'])
        for r in read(ROOT/'mouse/means.csv')}
    need(len(series)==12 and len(m)==4,'Panels and study means')
    alts={(int(r['week']),r['bar']):r for r in read(ROOT/'validation/next/shayan/marks.csv') if r['wave']=='b'}
    return series,m,alts


POINTS,PAPER,ALT=sources()


def axis(w,mode):
    hi,lo,t,b=PANELS[mode][WEEKS.index(w)]
    return hi,lo,F(t),F(b)


def slope(w,mode,bias=0):
    hi,lo,t,b=axis(w,mode)
    need(b-t>abs(bias),'Calibrated range')
    return (hi-lo)/(b-t+bias)


def pixels(w,mode,bar,reader=1):
    r=ALT[w,bar] if mode=='DA' and reader==2 else POINTS[w,mode,bar]
    values=tuple(F(r['y'+str(i)]) for i in range(1,11))
    need(tuple(sorted(values))==values and len(values)==10,'Unsorted or incomplete dots')
    return values


def aligned(w,mode,bar,reader=1):
    hi,lo,t,b=axis(w,mode)
    marks=pixels(w,mode,bar,reader)
    delta=0
    if mode=='DA' and (w,bar) in PAPER:
        delta=t+(hi-PAPER[w,bar])/slope(w,mode)-mean(marks)
        need(abs(delta)<1,'Printed anchor distant from plot')
    return tuple(y+delta for y in marks)


def values(w,mode,marks):
    hi,lo,t,b=axis(w,mode)
    return tuple(hi-slope(w,mode)*(y-t) for y in marks)


def check_axes(img):
    need(sha256(img.read_bytes()).hexdigest()==WEBP,'NIH Figure 4 version')
    from PIL import Image
    with Image.open(img) as original:
        grid=original.convert('L')
    need(grid.size==(1600,1708),'Figure size')
    for mode,x in [('DA',758),('LA',1300)]:
        for w in WEEKS:
            hi,lo,t,b=axis(w,mode)
            for pos in (t,b):
                mass=[]
                for y in range(round(pos)-5,round(pos)+6):
                    v=sum(255-grid.getpixel((c,y)) for c in range(x-2,x+3))
                    if v>30:mass.append((v,y))
                avg=F(sum(v*y for v,y in mass),sum(v for v,y in mass))
                need(abs(avg-pos)<=F('0.05'),'Tick centers')
            for bar in ARMS:
                for y in pixels(w,mode,bar):
                    # Bar areas are gray. Check very dark disks separate from gray fills.
                    cx=int(POINTS[w,mode,bar]['x'])
                    pts=[sum(grid.getpixel((px+i,int(y)+j))<88
                             for i in range(-4,5) for j in range(-4,5) if i*i+j*j<=22)
                         for px in range(cx-37,cx+38)]
                    need(max(pts)>=50,'Absent mark')
    print('PASS twelve tick centers and marker support on the pinned source image')


@lru_cache(None)
def bounds(w,mode,err,anchor,reader):
    """Optimize the mean gap. Subtraction removes the shared intercept."""
    r,v=(mean(pixels(w,mode,k,reader)) for k in ARMS)
    if mode=='DA' and anchor and (w,'A') in PAPER:
        for arm in ARMS:
            for direction in (-1,1):
                label=PAPER[w,arm]+(F(direction,20) if err else 0)
                hi,lo,t,b=axis(w,mode)
                displacement=t+(hi-label)/slope(w,mode)-mean(pixels(w,mode,arm,reader))
                need(abs(displacement)<=max(err,1),'Anchored dots need too much movement')
        center=PAPER[w,'B']-PAPER[w,'A']
        margin=F(1,10) if err else 0
        return center-margin,center+margin
    extremes=[(r-v+d)*slope(w,mode,bias) for d,bias in product((-2*err,2*err),repeat=2)]
    return min(extremes),max(extremes)


def interval(w,err,anchor=True):
    dd=[bounds(w,'DA',err,anchor,j) for j in (1,2)]
    d=(min(r[0] for r in dd),max(r[1] for r in dd))
    l=bounds(w,'LA',err,False,1)
    return d,l,(d[0]-l[1],d[1]-l[0])


def table():
    for w in WEEKS:
        for e in (0,2,4):
            for flag in (True,False):
                d,l,gap=interval(w,e,flag)
                need(gap[0]>0,'Direction changes at the selected display tolerance')
                print(w,e,'paper' if flag else 'chart',*[round(float(v),4) for block in (d,l,gap) for v in block],
                      'first tie',round(float(d[0]/l[1]),5) if l[1]>0 else 'none',
                      'last tie',round(float(d[1]/l[0]),5) if l[0]>0 else 'no finite upper')
    for w in (8,12):
        dark,light,gap=interval(w,4)
        need(light[0]>0 and dark[0]>light[1],'Dark and light main comparison')
    print('PASS sign on all three charts at both original readings')


if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('--image',type=Path)
    args=cli.parse_args()
    if args.image:check_axes(args.image)
    table()
