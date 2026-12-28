"""Post hoc sensitivity of one chart contradiction. No record identities inferred."""
from argparse import ArgumentParser
from fractions import Fraction as F
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
WEEKS = (8,10,12)
C,U = F(300),F(20)

# Six digits = zero-based a,b marker columns at weeks 8,10,12 in source order.
# These are mathematical examples. The first row has a separate proof below.
CENTERS = (
    ("000011",None), ("229922","1/4"), ("668800","3/10"), ("417753","13/32"),
    ("556676","13/41"), ("774499","3/10"), ("335544","1/5"), ("143335","1/6"),
    ("881188","1/5"), ("992267","2/9"))
BOUND = (
    ("910011",None), ("001122","1/4"), ("222200","1/3"), ("339933","1/4"),
    ("448844","3/10"), ("757797","23/57"), ("666666","7/22"), ("173355","1/6"),
    ("894488","1/5"), ("585579","1/5"))


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def intervals(data, reading, p, extra=F(0), shared=False):
    # y pixels increase downward. Translate both ticks of the a axis by -p
    # and both ticks of b by +p at 8 and 10. Markers move independently.
    out = []
    for w in WEEKS:
        for k in "ab":
            axis = data[k,"A",w]
            shift = (0 if w == 12 else (-1 if k == "a" else 1))
            delta = p*axis[0]
            center = shift*delta if shared else 0
            half = (delta if shared else 2*delta) + extra
            out.append([(v+center-half,v+center+half) for v in axis[reading+1]])
    return out


def check_fit(t,x,y):
    from verify import realize
    z,u = realize(t,C,U,x,y)
    S = C+(U+1)/min(t,1-t)
    g = 1+z/S
    require(0<t<1 and g>0 and abs(z)<=C and abs(u)<=U, "limits")
    for initial,(lo,hi) in ((S*t,x),(S*(1-t),y)):
        later = g*initial+u
        require(later>0 and lo<=later-initial<=hi, "recorded change")


def remainder(boxes,assignment):
    for j in range(6):
        require(sorted(int(row[j]) for row,_ in assignment)==list(range(10)), "permutation")
    def slots(code):
        return [row[int(i)] for i,row in zip(code,boxes)]
    for row,t in assignment[1:]:
        values = slots(row)
        for j in (0,2,4):
            check_fit(F(t), *values[j:j+2])
    return slots(assignment[0][0])


def lost_link(data,reading):
    """Keep all centers. A single unlinked pair can take its own ratio."""
    x,y,m,n,v,w = remainder(intervals(data,reading,0),CENTERS)
    t = F(1,100)
    check_fit(t,x,y)
    check_fit(t,v,w)
    # The two values in the disconnected measurement pair fit with u=-20.
    check_fit((m[0]+U)/(m[0]+n[0]+2*U),m,n)
    # With y retained, the untrusted x could be just below U. The other
    # two dates admit every 0<t<=1/100. z=(y-x)/(1-2t), u=x-t*z are
    # monotone in t there, so testing both endpoints suffices for the caps.
    for (a,_),(b,_) in ((x,y),(v,w)):
        for h in (F(0),t):
            z = (b-a)/(1-2*h)
            require(abs(z)<=C and abs(a-h*z)<=U,"small positive ratio")
    # Given any sufficiently small e>0, x=U-e, u=U, q=U-y>0, t=e/(q+e).
    q = U-n[0]
    require(0<q and q+q/99<=C, "completion")
    for e in (q/99,q/10**8):
        check_fit(e/(q+e),(U-e,U-e),n)
    # At +/-2 px one a-axis translation suffices to lower x by 4 slopes.
    # Every other marker can stay at its original voltage by moving with the ticks.
    base = intervals(data,reading,0)
    shifted = intervals(data,reading,2,shared=True)
    require(shifted[2][0][0]-U==F(31360,2447),"axis translation")
    require(all(lo<=a<=hi for group,limits in zip(base,shifted)
                for (a,_),(lo,hi) in zip(group,limits)), "unmoved amplitudes")


def quantities(data,r,p,e=F(0),single=F(0)):
    X,Y,A,B,_,_ = intervals(data,r,p,e)
    m,n = A[0][0]-single,max(v for _,v in B)
    M,N = -min(u for u,_ in X),-max(v for _,v in Y if v<0)
    require(m>=U and m>n and M>N>U, "critical marker inequalities")
    require(all(v<=-N or u>max(U,max(b for _,b in X)) for u,v in Y), "week 8 split")
    return m,n,M,N


def gap(vals):
    m,n,M,N = vals
    return (m+U)*(N-U)-(M-U)*(n+U)


def at_boundary(data,r,p,e,single):
    # Prove simultaneous attainability including every marker of both waves.
    m,n,M,N = quantities(data,r,p,e,single)
    require(gap((m,n,M,N))==0, "boundary equality")
    bx = intervals(data,r,p,e,True)
    a,b = bx[2][0]
    bx[2][0] = (a-single,b+single)
    row = remainder(bx,BOUND)
    t = (m+U)/(m+n+2*U)
    for j in (0,2,4):
        check_fit(t,*row[j:j+2])


def sensitivity(data,r,p):
    m,n,M,N = vals = quantities(data,r,p)
    D = gap(vals)
    require(D>0,"original contradiction")
    e = D/(m+n+M+N)
    require(e=={2:F(4006498682840,521895308163),4:F(5545706081880,8889199919891)}[p],
            "all-marker threshold")
    at_boundary(data,r,p,e,0)
    single = D/(N-U)
    if p==2:
        # Equality at m-U is still impossible. lost_link constructs values
        # for every larger tolerance, while retaining the other 59 centers.
        require(single>m-U==F(31360,2447) and gap(quantities(data,r,p,0,m-U))>0,"strict")
        symbol,single = ">",m-U
    else:
        require(single<m-U and single==F(2079639780705,653578594669),"closed")
        at_boundary(data,r,p,0,single)
        symbol = ">="
    print(f"Reading {r}, +/-{p} pixels: all markers e >= {e} uV, one marker d {symbol} {single} uV")


def pixel_switch(data,r):
    # D(p) decreases over this bracket. m,N decrease, M,n increase.
    # The two critical pairs at root p* fit with u=-20. Other slots
    # already fit at the left endpoint and their translated boxes only grow.
    lo,hi = F(417,100),F(418,100)
    a,b = quantities(data,r,lo),quantities(data,r,hi)
    require(gap(a)>0>gap(b) and a[0]>b[0] and a[1]<b[1] and a[2]<b[2] and a[3]>b[3],"bracket")
    require(a[0]+b[1]+2*U<C and b[2]+a[3]-2*U<C,"critical z caps")
    row = remainder(intervals(data,r,lo,shared=True),BOUND)
    require(all(x<=2<=y for x,y in row[4:]),"week 12 fits with z=0, u=2")
    for p in (lo,hi):
        m,n,M,N = quantities(data,r,p)
        row = intervals(data,r,p,shared=True)
        require((row[0][9][0],row[1][1][1],row[2][0][0],row[3][0][1])==(-M,-N,m,n),
                "extreme markers")
    lower,upper = F(417783368,10**8),F(417783369,10**8)
    require(lo<lower<upper<hi and gap(quantities(data,r,lower))>0>gap(quantities(data,r,upper)),
            "pixel-only switch")
    print(f"Reading {r}, 4.17783368 < pixel-only threshold < 4.17783369")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=HERE.parents[2])
    root = cli.parse_args().root.resolve()
    sys.path.insert(0,str(root/"validation"/"next"/"calibration"))
    sys.path.insert(0,str(root/"validation"/"next"/"shayan"))
    from trough import data
    source = data(root)
    for r in (1,2):
        lost_link(source,r)
        for p in (2,4):
            sensitivity(source,r,p)
        pixel_switch(source,r)
    print("PASS one link, 59-center completion, sharp uncertainty thresholds and two readings")


if __name__=="__main__":
    main()
