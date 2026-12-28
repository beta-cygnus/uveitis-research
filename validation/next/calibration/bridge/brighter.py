"""Sharp B416 brighter-input interval. Verify the continuous construction exactly."""
from fractions import Fraction as Q
from pathlib import Path
from fixed import read, check, curve

HERE = Path(__file__).resolve().parent


def proof():
    a,b,x,y = read(HERE.parents[1]/"pig")
    low,high = Q("0.9"),Q("1.1")
    gain = high
    U = y[3]/high-gain*b[3]/low
    spread = U-(x[0]/low-gain*a[0]/high)
    check(U==Q(84151,9900) and spread==Q(12532,2475))
    # The baseline b curve has already turned by 1. For q>=1 its final
    # value cannot increase. The baseline a curve cannot fall.
    check(b[1]/high > b[2]/low and b[3]/low>a[0]/high)
    A = tuple(v/high for v in a)
    B = Q(180),Q(240),b[2]/low,b[3]/low
    for measured,fit in ((a,A),(b,B)):
        check(all(low*f<=v<=high*f for f,v in zip(fit,measured,strict=True)))
    curve(A,B)
    E = (y[1]/high-x[1]/low)/gain
    check(E>0)

    # R=(.3q)^K. The upper limit is the unique positive root of P.
    def P(R):
        return A[2]*R*R+E*R-B[2]
    left,right = Q(0),Q(1)
    check(P(left)<0<P(right))
    for _ in range(80):
        mid = (left+right)/2
        if P(mid)<0:
            left = mid
        else:
            right = mid
    check(P(left)<0<=P(right))
    # For K=1, S=(q/3)^K=(10/9)R. For K=1/2, S/R is smaller.
    Rmax = Q("0.784271")
    Smax = Rmax*10/9
    check(right < Rmax < Smax < 1)
    for power,k in ((1,"1"),(2,"1/2")):
        lower = left**power*10/3
        upper = right**power*10/3
        n = lower*10**9//1
        check(1<lower<upper<3 and n==upper*10**9//1)
        print(f"K={k} maximum strictly between {n/1e9:.9f} and {(n+1)/1e9:.9f}")

    # All adjacent A curve comparisons reduce to the baseline check
    # above, as A(qx)=max(A(x),A(next)*(qx/next)^K) on each span.
    # For B at the 4th step, the edge from x to qx uses
    # E + A5*(.3)^K <= B4 and q^K >= 1. The edge from qx to 1
    # requires R*B4<=B5 and P(R)<=0.
    check(B[1]>E and (B[1]-E)**2>=Q("0.3")*A[2]**2)
    check(B[1]*Rmax<=B[2] and B[2]*Smax<=B[3] and B[1]>B[2])

    # Curves before gain and displacement, as functions of R or S.
    # Check both measured values and |u| at every affine breakpoint.
    # These functions are univariate by step and continuous on each
    # closed piece. The checked boxes extend beyond the true R,S range.
    def step(i,t):
        first = max(A[i],t*A[i+1]) if i<3 else A[3]
        second = (max(B[0],t*B[1]), max(B[1],E+t*A[2]), B[2],B[3])[i]
        u = (min(0,x[i]/low-gain*first) if i<2 else (Q("0.1") if i==2 else U))
        return first,second,u

    for i,top in enumerate((Smax,Rmax,Smax,Q(0))):
        cuts = {Q(0),top}
        if i<3:
            cuts.add(A[i]/A[i+1])
        if i<2:
            cuts.add(x[i]/(gain*low*A[i+1]))
            cuts.add(B[0]/B[1] if i==0 else (B[1]-E)/A[2])
        for t in sorted(t for t in cuts if 0<=t<=top):
            first,second,u = step(i,t)
            check(abs(u)<=U and min(first,second)>0)
            for truth,reading in ((first,x[i]),(second,y[i])):
                check(low*(gain*truth+u)<=reading<=high*(gain*truth+u))

    # Illustrate coincident inputs and the ordered knots directly at
    # three rational q values for each K. Not the continuity argument.
    for twice_k,vs in ((2,("1","1.5","2.6")),(1,("1","1.25","1.43"))):
        for v in map(Q,vs):
            # Only use rational projected knot ratios in this hand check.
            if twice_k==1:
                # sqrt of the nominal step ratio is irrational. For the
                # illustrative fit use an exact rational upper bound for it.
                S,R = v*Q(577351,10**6),v*Q(547723,10**6)
            else:
                S,R = v/3,v*Q("0.3")
            check(R<=left)
            q = v if twice_k==2 else v*v
            # Nominal and later knots must coincide at q=1.
            Aseq,Bseq,Xseq = [],[],[]
            for i,(strength,t) in enumerate(zip(map(Q,("0.1","0.3","1","3")),(S,R,S,Q(0)))):
                first,second,u = step(i,t)
                Aseq.extend((A[i],first))
                Bseq.extend((B[i],second))
                Xseq.extend((strength,q*strength))
            for wave in (Aseq,Bseq):
                for j,(first,second) in enumerate(zip(wave,wave[1:])):
                    check(first<=second if wave is Aseq or j<3 else first>=second)
                    lo,hi = sorted((first,second))
                    check(hi**2*Xseq[j]**twice_k<=lo**2*Xseq[j+1]**twice_k)
    print(f"PASS continuous brighter intervals at |u|<={U} with gain 1.10. "
          f"Necessary spread >= {spread} uV. Four steps, one right eye.")


if __name__=="__main__":
    proof()
