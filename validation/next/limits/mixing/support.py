"""Exact support bound for the unknown final eye shares. No optimization library."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from math import comb
from functools import lru_cache
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from popreview.proof import inputs, corners, NAMES, DATES
from contrast import ROOT, need, save, read

CAP={'0.3':F(181,1000),'-0.7':F(242,1000)}
GAINS=(F(23,20),F(6,5))
HEADER=('level','panel','week','reading','pixels','G','D_cap','lambda',
        'support_upper_uv','net_U_lower_uv','excludes_zero','excludes_20')


def split(pairs,count=5):
    # For a selected R and V pair, an inversion in R-V score
    # can always be swapped without loss. Unused mice may be anywhere.
    vals=sorted(pairs,key=lambda z:z[0]-z[1],reverse=True)
    n=len(vals)
    return max(sum(sorted(a for a,b in vals[:i])[-count:]) +
               sum(sorted(b for a,b in vals[i:])[-count:])
               for i in range(count,n-count+1))/count


def vertices(g,D):
    l=1/g
    d=(g-l)*D
    return tuple(dict.fromkeys([(l,l),(g,g),(l,l+d),(l+d,l),(g,g-d),(g-d,g)]))


@lru_cache(maxsize=2048)
def terms(panel,g,D,k):
    # s,t apply to a; x,y apply to the signed peak P, all final P_i >= 0.
    points=vertices(g,D)
    return tuple((s+k*x,t+k*y,k*x,k*y,
                  split([((1-s)*a-k*(1-x)*p,(t-1)*a-k*(y-1)*p)
                         for a,p in panel]))
                 for (s,x),(t,y) in product(points,repeat=2))


def upper(panel,chart,g,D,k):
    a,b=chart
    return max(sup+max(j*v-i*r for r,v in a)-min(n*v-m*r for r,v in b)
               for i,j,m,n,sup in terms(panel,g,D,k))


def validate(data):
    # Independent enumeration on signed toy scores with ties, skips, and inversions.
    for salt in range(22):
        vals=[(F((i*salt+i*i)%7-4,3),F((salt+2*i*i)%8-5,2)) for i in range(8)]
        brute=max((sum(vals[i][0] for i in a)+sum(vals[i][1] for i in b))/3
                  for a in combinations(range(8),3)
                  for b in combinations(set(range(8))-set(a),3))
        need(split(vals,3)==brute,'Disjoint split maximum')
    for z,cap in CAP.items():
        rows=read(HERE.parent/'distances/distances.csv')
        m=max(F(r['max_D']) for r in rows if r['scope']=='eye' and r['log_level']==z)
        need(0 < cap-m < F(1,1000),'Rounded control scale')
        ns=[len(data[-1][z,p]) for p in NAMES]
        need(sum(comb(n,5)*comb(n-5,5) for n in ns)==6070680,'Coverage')
    for g in GAINS:
        need(len(vertices(g,0))==2 and len(vertices(g,1))==4,'Limit shape')
        for D in CAP.values():
            pts=vertices(g,D)
            need(len(pts)==6 and all(1/g<=a<=g and 1/g<=p<=g and
                 abs(a-p)<=(g-1/g)*D for a,p in pts),'Hexagon')


def number(x):
    return f'{float(x):.8f}'


def main():
    data=inputs(ROOT)
    validate(data)
    rows=[HEADER]
    for z,g,w in product(CAP,GAINS,DATES):
        D=CAP[z]
        scores={}
        for panel,k in zip(NAMES,TUNING[z,g,w]):
            group=tuple(data[-1][z,panel])
            lam=F(k,100)
            for j,px in product([1,2],[0,4]):
                u=upper(group,corners(data,w,j,px),g,D,lam)
                lower=max(F(0),-u/(2*g))
                scores[panel,j,px]=lower
                rows.append([z,panel,w,j,px,float(g),float(D),float(lam),
                             number(u),number(lower),int(lower>0),int(lower>20)])
        need(all(scores[name,j,0]>=scores[name,j,4] for name,j in product(NAMES,[1,2])),
             'Envelope inclusion')
        print(z,float(g),w,'nominal and stress lower',
              *(number(min(v for key,v in scores.items() if key[-1]==px)) for px in (0,4)))
    save(HERE/'support.csv',rows,'--write' in sys.argv)
    print('PASS',len(rows)-1,'support certificates')

# Post hoc dual slopes, in hundredths. Any slope gives a valid certificate.
TUNING={
    ('0.3',F(23,20),8):(142, 138, 149, 115),
    ('0.3',F(23,20),12):(131, 126, 137, 107),
    ('0.3',F(6,5),8):(141, 136, 148, 114),
    ('0.3',F(6,5),12):(129, 124, 136, 106),
    ('-0.7',F(23,20),8):(401, 98, 58, 58),
    ('-0.7',F(23,20),12):(66, 56, 52, 52),
    ('-0.7',F(6,5),8):(73, 61, 57, 56),
    ('-0.7',F(6,5),12):(65, 54, 51, 51),
}
if __name__=='__main__':
    main()
