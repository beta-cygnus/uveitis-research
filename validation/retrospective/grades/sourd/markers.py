"""Check the ERG display reference against each pair of horizontal guides in S3/S4."""
import argparse
from pathlib import Path
import csv
import io
from itertools import product
from hashlib import sha256
from sourd import HERE, PDF, F, read, require

# Printed upper and lower labels in microvolts, baseline then week 10.
SCALES = {
  '1': {'DA3': (300,-200,300,-200), 'DA10': (200,-300,300,-300), 'LA3': (150,-50,200,-50)},
  '2': {'DA3': (200,-200,150,-100), 'DA10': (100,-300,150,-150), 'LA3': (100,-50,100,-50)}}
PICTURES = {'1':'7d7e6df70a48b278427981dec91971bc67387fab2ef61d39e64b5bc7e6ad98f0',
            '2':'f13bd90c08c5ab79ade513c32fb819eb34b78e6828a3a6b38865a065287f1bc8'}


def extract(source):
    from pypdf import PdfReader
    import numpy as np

    def runs(indices):
        return [(int(g[0]),int(g[-1]))
                for g in np.split(indices,np.where(np.diff(indices)>1)[0]+1) if len(g)]

    require(sha256(source.read_bytes()).hexdigest()==PDF,'Supplement version')
    pdf=PdfReader(source)
    f=io.StringIO(newline='')
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['eye','week','signal','axis_x','top','bottom','upper_guide','lower_guide'])
    for animal,page,centers in [('1',6,(918,1345,2753)),('2',8,(868,1331,2750))]:
        im=pdf.pages[page].images[0].image.convert('RGB')
        require(sha256(im.tobytes()).hexdigest()==PICTURES[animal],'Embedded raster')
        m=np.asarray(im)
        for mode,y in zip(('DA3','DA10','LA3'),centers):
            for j,mid in enumerate([431,898,1474,1940]):
                area=m[y-79:y+79,mid-25:mid+25]
                axis=mid-25+int(np.argmax((area.max(axis=-1)<130).sum(axis=0)))
                v=runs(np.flatnonzero(m[y-81:y+81,axis].max(axis=-1)<150))
                t,z=max(v,key=lambda p:p[1]-p[0])
                t+=y-81
                z+=y-81
                require(138<=z-t<=146,'Unrecognized axis')
                region=m[t:z+1,axis+28:axis+260]
                gray=(region.max(axis=-1)-region.min(axis=-1)<13)&(region.min(axis=-1)<237)
                lines=runs(np.flatnonzero(gray.sum(axis=1)>67))
                require(len(lines)==2,'Expected a pair of horizontal rules')
                pts=[(a+b)/2+t for a,b in lines]
                w.writerow([animal+'RL'[j%2],10*(j//2),mode,axis,t,z,*pts])
    return f.getvalue()


def to_uv(t,z,y,hi,lo,e):
    options=[hi-(y+c-t-a)*(hi-lo)/(z+b-t-a) for a,b,c in product((-e,e),repeat=3)]
    return min(options),max(options)


def compare(guides):
    blocks=read()
    a_err,b_err,base_err=[],[],[]
    coords={}
    for row in csv.DictReader(io.StringIO(guides)):
        eye,signal,week=row['eye'],row['signal'],int(row['week'])
        i=2*(week//10)
        hi,lo=SCALES[eye[0]][signal][i:i+2]
        t,z,p,n=[F(row[k]) for k in ('top','bottom','upper_guide','lower_guide')]
        require(t<p<n<z,'Guide sequence')
        k=eye,signal,week
        summ=blocks[k]['summary']
        a,b=summ['a_uv'][0],summ['response_uv'][0]
        def y(v):
            return t+(hi-v)*(z-t)/(hi-lo)
        a_err.append(abs(n-y(a)))
        b_err.append(abs(p-y(b+a)))
        base_err.append(abs(p-y(b)))
        require(k not in coords,'Duplicate chart')
        coords[k]=t,z,p,hi,lo
    require(len(coords)==24 and max(a_err)==F('1.34') and max(b_err)==F('1.62')
            and min(base_err)==F('11.594'),'Unexpected display distances')
    print('24 panels. Max lower, max upper using a+b, min upper using b alone, pixels',
          *map(float,[max(a_err),max(b_err),min(base_err)]))
    for eye in ('2R','2L'):
        for e in (0,1,2,4):
            before,after=[to_uv(*coords[eye,'DA10',w],e) for w in (0,10)]
            low,high=after[0]-before[1],after[1]-before[0]
            require(high>0 and (low>0)==(e<=(2 if eye=='2R' else 1)), 'Plot sensitivity')
            print(eye,'DA10 guide-only change in µV at',e,'pixels',round(float(low),3),round(float(high),3))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pdf',type=Path)
    parser.add_argument('--write',action='store_true')
    options=parser.parse_args()
    path=HERE/'guides.csv'
    if options.pdf:
        raw=extract(options.pdf)
        compare(raw)
        if options.write:
            path.write_bytes(raw.encode('utf8'))
        require(raw==path.read_text(encoding='utf8'),'Re-extraction')
    else:
        require(not options.write,'Writing needs the original PDF')
        compare(path.read_text(encoding='utf8'))
