"""Read distinct dark disks in Shayan 3B. No clinical labels or eye links."""
import argparse
import csv
from pathlib import Path
from itertools import product
import math
import hashlib
from io import BytesIO, StringIO
from statistics import mean
HERE=Path(__file__).resolve().parent
PANELS={(8,'Reg-2.3'):596,(8,'Vit_D-15'):771,(10,'Reg-2.3'):975,
        (10,'Vit_D-15'):1151,(12,'Reg-2.3'):1360,(12,'Vit_D-15'):1532}
AXES={8:(538,692.5,929.5,15,0),10:(918,694.5,930.,15,-5),12:(1302,693.5,929.5,20,-10)}
DIGEST='9509a4759a60babcce331288aa4d2b93684d3c2a751c4c3c0df749ab64f60beb'


def read(path):
    with path.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))


def write_text(items):
    h=StringIO()
    a=csv.DictWriter(h,fieldnames=list(items[0]),lineterminator='\n')
    a.writeheader()
    a.writerows(items)
    return h.getvalue()


def assess(path,write):
    # Optional. The dark cores remain visible under all four pixel cutoffs.
    from PIL import Image
    from scipy.ndimage import distance_transform_edt,maximum_filter
    import numpy as np
    b=Path(path).read_bytes()
    if hashlib.sha256(b).hexdigest()!=DIGEST:raise ValueError('Wrong version of Figure 3')
    im=np.asarray(Image.open(BytesIO(b)).convert('L'))
    assert im.shape==(969,1599)
    for week,(col,t,b,high,low) in AXES.items():
        strength=(im[:,col-13:col]<120).sum(axis=1)
        for tick in range(low,high+1,5):
            center=t+(high-tick)*(b-t)/(high-low)
            pts=np.nonzero(strength>=5)[0]
            assert min(abs(pts-center))<=1.1
    test={}
    primary=[]
    for u in [32,38,48,56]:
        dt=distance_transform_edt(im<u)
        candidates=np.argwhere((dt>=3.6)&(dt==maximum_filter(dt,9)))
        for (week,name),cx in PANELS.items():
            coords=[]
            for y,x in candidates:
                if abs(x-cx)>37 or not 720<=y<928:continue
                if not any((a-x)**2+(b-y)**2<49 for a,b in coords):
                    coords.append((int(x),int(y)))
            test[week,name,u]=coords
            if u==38:
                for x,y in coords:
                    primary.append(dict(week=week,series=name,x=x,y=y))
    for (week,name,u),pts in test.items():
        obj=test[week,name,38]
        if len(pts)!=len(obj) or any(min(math.hypot(x-a,y-b) for a,b in obj)>2 for x,y in pts):
            raise ValueError((week,name,u,pts,obj))
    text=write_text(primary)
    p=HERE/'positions.csv'
    if write:p.write_text(text,encoding='utf8',newline='\n')
    elif p.read_text(encoding='utf8')!=text:raise ValueError('Marker replay mismatch')
    print('Checked chart ticks, four dark-core thresholds and',len(primary),'locations')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('figure')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    assess(a.figure,a.write)
