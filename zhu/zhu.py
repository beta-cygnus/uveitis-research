"""Conditional lower counts for two change bars. Standard library except direct PDF replay."""
from pathlib import Path
from fractions import Fraction as F
import io
import hashlib
import argparse
import math

DIGEST='a7640ff9063ec49623dbf7c813ebc671713bcafa9d2ee3fac068df696de0c2c4'
# PDF image-object pixel rows, inclusive spans of the zero line, bar and cap
LINES={4:((993,996),(1325,1330),(1404,1407)),
       6:((3905,3910),(4153,4164),(4242,4249))}
SPECS={4:((1550,1584),1248,35,((985,1006),(1318,1339),(1396,1415))),
       6:((3417,4487),2346,60,((3894,3915),(4146,4174),(4231,4262)))}

def replay(path):
    import pypdf
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=DIGEST:
        raise ValueError('Coordinates apply to a different version of the open PDF.')
    doc=pypdf.PdfReader(io.BytesIO(data))
    for page,(size,x,w,windows) in SPECS.items():
        img=doc.pages[page-1].images[0].image.convert('L')
        if img.size!=size:
            raise ValueError('Unexpected image size')
        pix=img.load()
        for (a,b),ref in zip(windows,LINES[page]):
            rows=[j for j in range(a,b) if sum(pix[i,j]<74 for i in range(x-w,x+w))>w*1.2]
            if rows!=list(range(ref[0],ref[1]+1)):
                raise ValueError(f'Stroke changed on page {page}')

def bound(k,mode,n=12):
    spans=LINES[k]
    if mode in ('ink','expanded'):
        extra=int(mode=='expanded')
        high0=spans[0][1]+extra
        low1=spans[1][0]-extra
        high2=spans[2][1]+extra
    else:
        x,y,z=[F(a+b,2) for a,b in spans]
        high0,low1,high2=x+mode,y-mode,z+mode
    h,e=low1-high0,high2-low1
    return math.ceil(F(n*h*h,h*h+(n-1)*e*e))

def result(mode):
    a,b=bound(4,mode),bound(6,mode)
    return a,b,max(0,a+b-12)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf',type=Path)
    args=parser.parse_args()
    if args.pdf:
        replay(args.pdf)
    expected={0:(8,6,2),2:(8,5,1),'ink':(8,5,1),3:(7,5,0),'expanded':(7,5,0)}
    for mode,ref in expected.items():
        if result(mode)!=ref:
            raise ValueError('Check the count calculation')
        print(mode,*ref)
