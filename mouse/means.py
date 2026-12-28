"""Conditional count bounds from printed group means, standard library only."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
from math import ceil, floor, sqrt
from pathlib import Path
import re
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ARTICLE = 'a9bf0031229382dca5e8f918ea6149a61029f87a8bf645d61eb1df68fff5353e'
RUBRIC = '9851462bb26c07b4e41a8efd93caa644dc5ae0b301a3cf322f1edb85134c16be'
R = F(1,20)

def read_means():
    with (HERE/'means.csv').open(encoding='utf8') as f:
        return {(s,int(t)):tuple(map(F,(x,y,z))) for s,t,x,y,z in list(csv.reader(f))[1:]}

def parse(path,digest):
    data=path.read_bytes()
    if sha256(data).hexdigest()!=digest:
        raise ValueError('Not the reviewed article version')
    return ET.fromstring(data)

def validate_xml(data,article=None,rubric=None):
    def clean(e):
        return ' '.join(''.join(e.itertext()).split()).replace('−','-')
    if article:
        root=parse(article,ARTICLE)
        pars=[clean(root.find(f".//p[@id='P{i}']")) for i in range(18,22)]
        f4=clean(root.find(".//fig[@id='F4']"))
        if ('five matched subjects per group' not in pars[0] or '10 eyes per group' not in pars[0]
            or 'mean ± SEM' not in pars[0] or 'mean ± SEM' not in f4
            or 'five mouse-level averages per group' not in f4):
            raise ValueError('Unverified units')
        for t in (8,12):
            cols=[re.search(r'(\d\.\d) versus (\d\.\d) at week '+str(t),pars[1]).groups(),
                  re.search('week '+str(t)+r' \((\d\.\d) versus (\d\.\d)',pars[2]).groups()]
            txt=pars[3].split('week '+str(t)+',',1)[1]
            cols.append(re.findall(r'(-?\d+\.\d) μV',txt)[:2])
            for i,key in enumerate(['Vit_D-15','Reg-2.3']):
                if tuple(F(c[i]) for c in cols)!=data[key,t]:
                    raise ValueError('Transcription mismatch')
    if rubric:
        root=parse(rubric,RUBRIC)
        if 'or disruption of retinal lamination' not in clean(root.findall('.//table-wrap')[1]):
            raise ValueError('Check OCT rubric')

def interval(n,m,q):
    lo,hi=n*max(F(),m-R),n*min(F(4),m+R)
    if q:
        lo,hi=q*ceil(lo/q),q*floor(hi/q)
    if lo>hi:
        raise ValueError('Unattainable rounded mean')
    return lo,hi

def grades(n,a,b,q):
    # x and y are the nearest feasible totals as these printed means all increase.
    x=interval(n,a,q)[1]
    y,z=interval(n,b,q)
    if x>=y or x<=0 or y>=4*n:
        raise ValueError('Design requires increasing interior means')
    def possible(k):
        # Most initial and least final total on the k decreasing units.
        diff=min(4*k,x)-max(0,y-4*(n-k))
        return diff>=k*q if q else diff>0
    down=(0,max([0]+[k for k in range(1,n+1) if possible(k)]))
    positive=(ceil(y/4), min(n,floor(z/q)) if q else n)
    return down,positive

def neg(n,m,r=R):
    if abs(m)<=r:
        raise ValueError('Ambiguous sign')
    return (1,n) if m<0 else (0,n-1)

def joint(n,*bounds):
    # Outcomes have independent constraints on their marginal sums only.
    return max(0,sum(a for a,b in bounds)-(len(bounds)-1)*n),min(b for a,b in bounds)

def calculate(data):
    for key in ('Reg-2.3','Vit_D-15'):
        f,o,e=data[key,8]
        g,p,h=data[key,12]
        for n,unit in [(10,'eye'),(5,'mouse_mean')]:
            for model,q in [('bounded',F(0)),('whole_eye',F(n,10))]:
                fd,fp=grades(n,f,g,q)
                od,op=grades(n,o,p,q)
                end=neg(n,h)
                both=joint(n,neg(n,e),end)
                worse=neg(n,h-e,2*R)
                bounds={'fundus_positive_12':fp,'oct_positive_12':op,
                        'both_positive_12':joint(n,fp,op),
                        'both_positive_low_12':joint(n,fp,op,end),
                        'erg_low_12':end,'erg_low_both':both,'erg_fall':worse}
                for name,down in [('fundus',fd),('oct',od)]:
                    bounds[name+'_fall']=down
                    for sign,erg in [('low_12',end),('low_both',both),('erg_fall',worse)]:
                        bounds[name+'_fall_'+sign]=joint(n,down,erg)
                if n==10 and q==1:
                    y,z=interval(n,p,q)
                    bounds['oct_maximum_12']=(max(0,int(y-3*n)),floor(z/4))
                for event,(low,high) in bounds.items():
                    yield key,unit,n,model,event,low,high

def render(data):
    stream=io.StringIO()
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['series','unit','n','scale','event','min','max'])
    writer.writerows(calculate(data))
    return stream.getvalue()

def zero_overlap(data):
    # Necessary conditions only. The manuscript reports SEM over five bilateral
    # mouse averages even when an eye-level overlap is being considered.
    for key,u,n,scale,t,lo,_ in calculate(data):
        if scale!='bounded' or t!='both_positive_12' or not lo:
            continue
        deficit=-data[key,12][2]-R
        if deficit<=0:
            continue
        k=n-lo
        if k==0:
            raise ValueError('Zero overlap already excluded')
        m=min(5,k)
        yield (key,u,k,deficit*n/k,m,deficit**2*F(5-m,m*4))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--article',type=Path)
    p.add_argument('--rubric',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    data=read_means()
    validate_xml(data,a.article,a.rubric)
    text=render(data)
    dst=HERE/'bounds.csv'
    if a.write:
        dst.write_bytes(text.encode('ascii'))
    if dst.read_text(encoding='ascii')!=text:
        raise ValueError('Changed bounds')
    print(len(text.splitlines())-1,'conditional count bounds checked')
    for key,u,k,gap,m,sem2 in zero_overlap(data):
        print(f'{key} zero {u} overlap requires an extreme deficit >= {float(gap):.2f} uV'
              f' and a mouse SEM >= {sqrt(sem2):.6f} uV (rounded)')
