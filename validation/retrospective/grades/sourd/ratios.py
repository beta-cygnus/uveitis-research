"""Can any separate eye and response factors reproduce both longitudinal ratios?"""
import csv
import io
import argparse
from collections import Counter
from itertools import product
from sourd import EYES, BOTH, HERE, F, endpoint, read, require


def divide(a,b):
    # Positive centers then lower and upper limits, disjoint observations.
    require(min(a+b)>0,'Positive ratios only')
    return a[0]/b[0],a[1]/b[2],a[2]/b[1]


def change(records,eye,signal,component):
    return divide(*(endpoint(records[eye,signal,t],component) for t in (10,0)))


def classify(q):
    if q[1]>F(13,10) or q[2]<F(7,10):
        return 'always'
    if q[1]>=F(7,10) and q[2]<=F(13,10):
        return 'never'
    return 'variable'


def relative(records,animal,signal,component):
    return divide(*(change(records,animal+side,signal,component) for side in 'LR'))


def model(q):
    # Minimal fourth power of the per-ratio symmetric departure factor.
    x=min(max(F(1),q[1]),q[2])
    g4=max(x,1/x)
    # A sharp construction for this one pair of signals. On the log scale
    # put +log(x)/4 on the diagonal and -log(x)/4 on the off-diagonal.
    # Check equality after raising positive ratios and factors to power 4.
    require((x*x/(1/x)**2)==x**4,'Residual construction')
    return g4


def analyse():
    r=read()
    f=io.StringIO(newline='')
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['animal','measure','response_vs_LA3','summary','min','max','factor_min',
                    'factor_fourth_power','max_as_fraction'])
    # The article uses 30% as a reference. Do not apply this to P.
    labels={}
    for eye in EYES:
        cells=('DA0.01','DA3','DA10','LA3','LA30')
        for s in cells:
            labels[eye,s]=classify(change(r,eye,s,'response_uv'))
        print('30 percent display screen',eye,*[labels[eye,s] for s in cells])
    require(Counter(labels.values())=={'always':4,'never':11,'variable':5},'Threshold counts')
    require({k for k,v in labels.items() if v=='always'}==
            {('1R','DA0.01'),('2L','DA0.01'),('2R','LA3'),('2R','LA30')},'Stable crossings')
    g_values = []
    for animal,comp in product('12',('response_uv','P')):
        label = 'amplitude' if comp=='response_uv' else 'peak'
        names = ('DA0.01','DA3','DA10','LA30') if comp=='response_uv' else BOTH[:2]
        ref=relative(r,animal,'LA3',comp)
        for s in names:
            q=divide(relative(r,animal,s,comp),ref)
            g4=model(q)
            writer.writerow([animal,label,s,*(f'{float(v):.6f}' for v in q),
                            f'{float(g4)**.25:.6f}',str(g4),str(q[2])])
            if s in ('DA3','DA10'):
                require(q[2]<1,'Expected under-one double ratio')
            if s=='DA10':
                g_values.append(round(float(g4)**.25,5))
    require(g_values==[1.03646,1.04829,1.12760,1.11296],'Factor floors')
    return f.getvalue()


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    report=analyse()
    file=HERE/'ratios.csv'
    if args.write:
        file.write_bytes(report.encode('utf-8'))
    require(report==file.read_text(encoding='utf-8'),'Interaction digest')
    print('PASS separate response, animal and eye factors, 12 comparisons')
