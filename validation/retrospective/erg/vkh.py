"""Check contrasts between two published example panels, without inferring eye identity."""
from argparse import ArgumentParser
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
from statistics import median
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
M = [1,6,12,48]
MIX = F(3,2)


def need(ok,label):
    if not ok:
        raise ValueError(label)


def source(path):
    need(sha256(path.read_bytes()).hexdigest() ==
         '8f449c58c932f5e10db5fb6b0ea480e6f3bab8ceda8ec3b75d47fbc7cca7accb','Supplement 1')
    with ZipFile(path) as z:
        need(sha256(z.read('word/media/image1.png')).hexdigest() ==
             '3469e3a37683929e5b89c7b87fb75ecd42713540f26605a7de8f0bcadf965763','Source image')


def transcription(data,path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        rd = csv.reader(f)
        need(next(rd)==['panel','month','dark_a','dark_b','light_a','light_b'],'Column names')
        rows = {}
        for panel,month,*values in rd:
            key=panel,int(month)
            need(key not in rows and len(values)==4,'Rows')
            rows[key]=list(map(F,values))
            need(min(rows[key])>0,'Selected amplitudes')
    need(set(rows)==set(product('AB',M)),'Missing panels')
    for j,setting in enumerate(('dark','light')):
        for k,name in enumerate(('a_gap_tenths','b_gap_tenths')):
            diff=[10*(rows['B',m][2*j+k]-rows['A',m][2*j+k]) for m in M]
            need(diff==data[setting][name],'Panel subtraction')
    def z(panel):
        a,b,c,d=rows[panel,12]
        return b-a-MIX*(d-c)
    need([z('A') < -30,z('B') > 30]==data['M12_Z_below_minus_30_above_plus_30'],'Opposite signs')


def pixels(data,path):
    # Optional source replay with Pillow. Measure the original unscaled RGB grid.
    from PIL import Image
    need(sha256(path.read_bytes()).hexdigest() ==
         '103b3b022b1c801ffeb9d1169cd406150e2331bb243b6068d0458727feb64df1','Figure 3')
    with Image.open(path) as im:
        need(im.size==(708,728) and im.mode=='RGB','Image size')
        def bands(test):
            groups=[list(g) for yes,g in groupby(range(555,684),key=test) if yes]
            return [y[0]+y[-1] for y in groups]  # units of half pixels
        def gray3(x,y):
            return sum(im.getpixel((x,y)))
        for setting,xs in [('dark',(95,167,240,313)),('light',(436,509,582,655))]:
            seg=data[setting]
            grid=bands(lambda y:median(gray3(x,y) for x in range(xs[0]-35,xs[-1]+35))<3*243)
            need(len(grid)==7 and grid[-1]-grid[0]==2*seg['axis_px'],'Grid')
            delta=[]
            for x in xs:
                pair=bands(lambda y:sum(gray3(k,y) for k in range(x-3,x+4))<21*218)
                need(len(pair)==2,'Marker bands')
                delta.append(pair[0]-pair[1])
            need(delta==seg['marker_gap_half_px'],'Marker differences')


def replay(data):
    need(data['month']==M,'Months')
    gaps={}
    for setting in ('dark','light'):
        s=data[setting]
        a,b=s['a_gap_tenths'],s['b_gap_tenths']
        gaps[setting]=[F(y-x,10) for x,y in zip(a,b)]
        print(setting,'B minus A peak gaps',*map(float,gaps[setting]))
    bad={}
    for e in (3,4,5,6):
        bad[e]={}
        for mode in ('dark','light'):
            s=data[mode]
            for m,v,y in zip(M,s['b_gap_tenths'],s['marker_gap_half_px']):
                possibilities=[s['axis_uv']*(F(y,2)+u)/(s['axis_px']+z)
                               for u,z in product((-2*e,2*e),repeat=2)]
                distance=max(min(possibilities)-F(v+1,10),F(v-1,10)-max(possibilities))
                if distance>0:
                    bad[e][mode,m]=distance
        print(e,'px. Separated gaps in microvolts',
              {k:float(v) for k,v in bad[e].items()})
    need(set(bad[4])=={('dark',12),('dark',48),('light',6)},'Four-pixel check')
    need(set(bad[5])=={('dark',12)} and not bad[6],'Wider tolerances')
    start=gaps['dark'][1]-MIX*gaps['light'][1]
    need(start==F('-10.9') and data['M12_Z_below_minus_30_above_plus_30']==[True,True],'Signs')
    # The source states one decimal for the chosen amplitudes. The two errors
    # contributing to a peak may each be up to 0.05 under ordinary rounding.
    radius=F('0.10')*(1+MIX)
    need(start+2*radius==F('-10.4') and 30>radius,'Rounding')
    print('PASS panel arithmetic. Sign flags require manual source verification or --table.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--supplement',type=Path)
    parser.add_argument('--figure',type=Path)
    parser.add_argument('--table',type=Path)
    args=parser.parse_args()
    data=json.loads((HERE/'vkh.json').read_text(encoding='ascii'))
    if args.supplement:
        source(args.supplement)
    if args.table:
        transcription(data,args.table)
    if args.figure:
        pixels(data,args.figure)
    replay(data)
