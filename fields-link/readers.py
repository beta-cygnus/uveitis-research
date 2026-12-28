"""Aggregate-only reader agreement checks. No files are created by the default run."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def inputs():
    with (HERE / 'published.csv').open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            yield (row['method'], F(row['kappa']),
                   *[tuple(F(x)/100 for x in row[f'grader{i}_percent'].split())
                     for i in [1, 2]])


def counts(proportions, n):
    """Integers whose unweighted percentages round to the given hundredths, allowing ties."""
    out = tuple(round(p*n) for p in proportions)
    if sum(out)==n and all(abs(F(k,n)-p) <= F(1,20000) for k,p in zip(out,proportions)):
        return out
    return None


def margin_pairs(a,b,limit=500):
    if not 1 <= limit <= 9999:
        raise ValueError('N bound must keep the rounded numerator unique')
    for n in range(1,limit+1):
        r = counts(a,n)
        if r:
            c = counts(b,n)
            if c:
                yield n,r,c


def feasible_hidden(a,b,m):
    """Sharp limits on first diagonal cell given total mismatches m."""
    n=sum(a)
    if n!=sum(b) or len(a)!=len(b) or len(a)<2:
        raise ValueError('incompatible margins')
    hi=[min(r,c) for r,c in zip(a,b)]
    lo=[max(0,(r+c-m+1)//2) for r,c in zip(a,b)]
    if (not sum(lo)<=n-m<=sum(hi)) or any(x>y for x,y in zip(lo,hi)):
        return None
    return max(lo[0],n-m-sum(hi[1:])),min(hi[0],n-m-sum(lo[1:]))


def candidates(a,b,k):
    n=sum(a)
    den=n*n-sum(x*y for x,y in zip(a,b))
    if not den:
        return
    for m in range(n+1):
        if abs(1-F(m*n,den)-k)<=F(1,200):
            z=feasible_hidden(a,b,m)
            if z:
                yield m,z


def relaxed(a,b,k):
    """Outer bounds on the first-category overlap without choosing N."""
    err=F(1,20000)
    p0,q0=a[0],b[0]
    exp_lo=sum(max(0,p-err)*max(0,q-err) for p,q in zip(a,b))
    upper=(1-k+F(1,200))*(1-exp_lo)
    return {
        'one_reader_only':(max(0,abs(p0-q0)-2*err),upper),
        'both_invisible':(max(0,(p0+q0-2*err-upper)/2),min(p0,q0)+err),
        'both_visible':(max(0,1-(p0+q0+2*err+upper)/2),1-max(p0,q0)+err)
    }


def amd_tables():
    # Adjacent aggregate study: adjudication changes disagreements only.
    n=138
    seen=set()
    for i in range(8):
        for j in range(132):
            m=n-i-j
            # No need to consider more disagreements than could round to kappa.
            if F(m,n) > 1-F(8665,10000):
                continue
            for b in range(m+1):
                c=m-b
                den=n*n-(i+b)*(i+c)-(j+b)*(j+c)
                if den and abs(1-F(n*m,den)-F(867,1000))<=F(1,2000):
                    seen.add((i,b,c,j))
    return sorted(seen)


def summary():
    rows=[]
    for method,k,a,b in inputs():
        fits=list(margin_pairs(a,b))
        if len(fits)!=1:
            raise ValueError('expected one compatible denominator below the search limit')
        n,r,c=fits[0]
        possible=list(candidates(r,c,k))
        if not possible:
            raise ValueError('no compatible rounded kappa')
        row=dict(method=method,compatible_n=n,reported_318_compatible=int(n==318),
                 min_full_mismatch=min(m for m,_ in possible),
                 max_full_mismatch=max(m for m,_ in possible))
        for key in ('both_invisible','one_reader_only','both_visible'):
            low=high=''
            if method=='CFP':
                lo=min(z[0] for m,z in possible)
                hi=max(z[1] for m,z in possible)
                cnt=r[0]+c[0]
                low,high={'both_invisible':(lo,hi),'one_reader_only':(cnt-2*hi,cnt-2*lo),
                          'both_visible':(n-cnt+lo,n-cnt+hi)}[key]
            row[key+'_min'],row[key+'_max']=low,high
        rows.append(row)
    return [{key:str(v) for key,v in row.items()} for row in rows]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true',help='Regenerate only bounds.csv')
    args=p.parse_args()
    rows=summary()
    path=HERE/'bounds.csv'
    if args.write:
        with path.open('w',encoding='utf-8',newline='') as stream:
            w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    with path.open(encoding='utf-8',newline='') as stream:
        if rows!=list(csv.DictReader(stream)):
            raise ValueError('Table differs from recomputed values')
    method,k,a,b=next(inputs())
    if method!='CFP':
        raise ValueError('CFP row must come first')
    print('CFP outer limits under shared raw proportions and kappa, percentages')
    for key,(lo,hi) in relaxed(a,b,k).items():
        print(key, f'{float(100*lo):.5f} to {float(100*hi):.5f}')
    print('Feasible AMD control tables (both ungradable, one, other, both gradable)',amd_tables())
    print('Verified all five summaries')


if __name__=='__main__':
    main()
