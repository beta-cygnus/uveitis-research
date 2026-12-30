"""Lower bound on week-8 corrected peak separation with a separate gain per eye."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean
from math import lcm, comb
from argparse import ArgumentParser
from functools import lru_cache
import sides
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'mixedwitness'))
import dots


def minima(pairs, G, select=5):
    """Assign complete pairs to R or V or leave them out, minimizing baseline cost."""
    P,Q=G.numerator,G.denominator
    unit=lcm(*(v.denominator for pair in pairs for v in pair))
    # (1-H, 1-L) = (P-Q)/(P*Q) * (-P, Q) for G = P/Q.
    states={(0,0,0,0):0}
    for left,right in pairs:
        x,y=sorted((int(left*unit),int(right*unit)))
        # The index is the number of high reciprocal gains in this pair.
        r=(Q*(x+y), Q*x-P*y, -P*(x+y))
        v=(-Q*(x+y), P*x-Q*y, P*(x+y))
        future=states.copy()
        for (a,b,n,m),cost in states.items():
            if a<select:
                for i,val in enumerate(r):
                    key=(a+1,b,n+i,m)
                    if key not in future or cost+val<future[key]:
                        future[key]=cost+val
            if b<select:
                for i,val in enumerate(v):
                    key=(a,b+1,n,m+i)
                    if key not in future or cost+val<future[key]:
                        future[key]=cost+val
        states=future
    factor=F(P-Q,P*Q*unit*select*2)
    return {(n,m):states[select,select,n,m]*factor
            for n,m in product(range(2*select+1),repeat=2)}


def trial():
    """Independent full enumeration of small signed and tied examples."""
    from itertools import combinations
    for G in (F(1),F(11,10),F(29,20)):
        pairs=((F(7,3),F(-1)),(F(0),F(5)),(F(1),F(1)),(F(3),F(11,7)),(F(4),F(-1,2)))
        brute={}
        for r in combinations(range(5),2):
            for v in combinations(sorted(set(range(5))-set(r)),2):
                def values(group,s):
                    eyes=[x for i in group for x in pairs[i]]
                    return [ (sum(bits),s*sum((1-(G if h else 1/G))*x for h,x in zip(bits,eyes))/4)
                             for bits in product((0,1),repeat=4)]
                for (n,x),(m,y) in product(values(r,1),values(v,-1)):
                    key=n,m
                    brute[key]=min(brute.get(key,x+y),x+y)
        dots.check(brute==minima(pairs,G,2),'Exact small roster replay')


@lru_cache(None)
def baseline(panel,G):
    peaks=[tuple(b-a for a,b in eyes) for (p,r),eyes in sides.recorded().items() if p==panel]
    result=minima(peaks,G)
    dots.check(len(result)==121,'Endpoint counts')
    return result


def lower(data, controls, panel, G, e, second):
    min_peak=F(113)
    # Relax follow-up and wave correspondences while retaining complete bilateral control pairs.
    marks,bars,printed=data
    top,bot=(F(marks[8,'a','A'][k]) for k in ('top_y','bottom_y'))
    y0,y1=(F(marks[8,'b','A'][k]) for k in ('top_y','bottom_y'))
    H,L=G,1/G
    src=bars if second else marks
    starts=sorted((p for (name,i),(a,p) in controls.items() if name==panel),reverse=True)
    dots.check(len(starts)>=10 and min(starts)>=min_peak and G>=1 and e>=0,'Domain')
    base=(1-H)*mean(starts[:5])+(L-1)*mean(starts[5:10])
    # Cross-check. For R the least favorable weight on a positive baseline P is H.
    # For V it is L. Each exception raises the contrast by at least (H-L)*min_peak/10.
    exact=baseline(panel,G)
    def totals(j):
        s=1-2*j
        def ys(q):
            row=src[8,q,'AB'[j]]
            return [F(row['y'+str(i)]) for i in range(1,11)]
        a=sorted(ys('a'), reverse=j==0)
        b=sorted(ys('b'), reverse=j==1)
        for n in range(11):
            h=(H*n+L*(10-n))/10
            correction=(H-L)*min_peak*((10-n) if j==0 else n)/10
            marked_a=s*(H*sum(a[:n])+L*sum(a[n:]))/10+e*h
            # Subtract the mean before displacing b markers. A common shift is
            # already accounted for by allowing printed rounding of the b mean.
            spread=s*(n*mean(b)-sum(b[:n]))+2*e*n*(1-F(n,10))
            b_max=h*(s*printed[8][j]+F(1,20))+(H-L)*500*spread/((y1-y0-2*e)*10)
            yield h,marked_a,-b_max,n,correction
    def terms():
        for (r,yr,br,n,cr),(v,yv,bv,m,cv) in product(totals(0),totals(1)):
            a_min=min(100*(r-v)-200*(yr+yv-(r-v)*(top+i))/(bot+k-top-i)
                      for i,k in product((-e,e),repeat=2))
            # Side rounding cancels in each mouse. Only pairs with distinct
            # endpoint gains can contribute error. Each such pair contributes
            # <= 0.01*(H-L)/10 to the contrast with unrounded starting peaks.
            mixed=min(n,10-n)+min(m,10-m)
            baseline_cost=exact[n,m]-mixed*(H-L)/1000
            dots.check(exact[n,m]>=base+cr+cv,"Coarse baseline bound")
            margin=baseline_cost+br+bv+a_min
            yield margin,margin/(2+r+v),margin-3*(2+r+v),margin-4*(2+r+v)
    return tuple(map(min,zip(*terms())))


def fixed(q):
    # Negative floors also round toward minus infinity.
    return f"{(q*10000)//1/10000:.4f}"


def main():
    args=ArgumentParser(description=__doc__)
    args.add_argument('--write',action='store_true',help='Write the sensitivity table')
    save=args.parse_args().write
    data,pairs=dots.load(HERE.parents[3])
    panels=sorted(set(n for n,i in pairs))
    sizes=[sum(p==panel for p,i in pairs) for panel in panels]
    dots.check(sum(comb(n,5)*comb(n-5,5) for n in sizes)==6070680,'Coverage')
    trial()
    lines=['panel,G,pixels,reading,margin_uv,error_floor_uv,margin_at_3_uv,margin_at_4_uv']
    for g,e in product(('1.05','1.10','1.119','1.12','1.125','1.15'),(2,4)):
        table=[]
        for panel,second in product(panels,(False,True)):
            result=lower(data,pairs,panel,F(g),F(e),second)
            lines.append(','.join([panel,g,str(e),str(int(second)+1),*map(fixed,result)]))
            table.append(result)
        row=tuple(map(min,zip(*table)))
        if g=='1.10' and e==4:
            dots.check((row[0]>=F('12.6344') and row[1]>F('3.1514529')
                        and row[2]>0 and row[3]<0),'Error sensitivity')
        if (g,e) in (('1.119',4),('1.125',2)):
            dots.check(row[0]>0, 'Sufficient exclusion')
        print(g,e,*map(fixed,row))
    path=HERE/'peak_floor.csv'
    body='\n'.join(lines)+'\n'
    if save:
        path.write_text(body,encoding='ascii',newline='\n')
    dots.check(path.read_text(encoding='ascii')==body,'Results table')
    print('PASS 96 cases, 121 endpoint counts each, signed peaks and additional error')


if __name__=='__main__':
    main()
