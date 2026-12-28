"""Exact weaker-input half of the B416 interval with a moving trough."""
from fractions import Fraction as Q
from pathlib import Path
from fixed import read, check


def prove():
    a,b,x,y = read(Path(__file__).resolve().parents[2]/"pig")
    low,g = Q("0.9"),Q("1.1")
    U = Q(84151,9900)
    # Input ratio q in [1/3,1]. At input .3q the b magnitude can
    # be no more than (3q)^K times its earlier value at input .1.
    B = (b[0]/low,(y[1]/g-U)/g,b[2]/low,b[3]/low)
    D = B[1]/B[0]
    check(D==Q(2517839,2165537) and 1<D and D**2<3)
    for p in (1,2):
        bound = D**p/3
        print(f"K=1/{p} weak-input endpoint {bound} = {float(bound):.10f}")
    # v=q^K, S=(3q)^K, T=(q/.3)^K. Each satisfies
    # D<=S<=3^K and T>=D*sqrt(10/9). B is the same at x and qx.
    check(B[1]>B[2]>B[3] and B[2]/B[3]<=D and
          (B[1]/B[2])**2<=D**2*10/9)
    shifts = (-Q(3),U,U,U)
    for before,after,f,u in zip(b,y,B,shifts,strict=True):
        check(low*f<=before<=g*f and low*(g*f+u)<=after<=g*(g*f+u))

    # A3=a3/.9, A4=max(L4,H5/T), A5=64, A6=L6, where
    # Li=ai/1.1 and Hi=(xi/1.1-U)/1.1. For the later inputs use
    # A'3=A3, A'4=max(H4,v*L4), A'5=max(H5,v*64), A'6=max(H6,v*L6).
    A3,L4,A5,L6 = a[0]/low,a[1]/g,Q(64),a[3]/g
    H4,H5,H6 = ((m/g-U)/g for m in x[1:])
    check(0<A3<=H4<=L4<H5<A5<H6<L6)
    check(L4**2>=Q("0.3")*A5**2)
    check(H4**2>=Q("0.3")*H5**2)
    check(H4<=D*A3 and L4**2<=3*A3**2)
    check(H6<=D*A5 and L6**2<=3*A5**2)
    # T>=1.22 holds for both K. This rational bound is sufficient
    # for all measurements. For the B ratio above use the sharper
    # T>=D*sqrt(10/9) instead.
    T0 = Q("1.22")
    check(1<T0 and T0**2<=D**2*10/9 and H5/T0<=a[1]/low)
    check(max(L4,H5/T0)<=H5)
    for v,base in zip((A3,L4,A5,L6),a,strict=True):
        check(low*v<=base<=g*v)
    for (lo,hi),after,u in zip(((A3,A3),(H4,L4),(H5,A5),(H6,L6)),x,shifts,strict=True):
        check(abs(u)<=U and low*(g*hi+u)<=after<=g*(g*lo+u))

    # Adjacent ratios follow for every q from the comparisons just
    # checked. Additionally exercise exact rational points at K=1.
    for q in (D/3,Q("0.4"),Q("0.6"),Q("0.9"),Q(1)):
        v,S,T = q,3*q,q*10/3
        A = (A3,max(L4,H5/T),A5,L6)
        later = (A3,max(H4,v*L4),max(H5,v*A5),max(H6,v*L6))
        for first,second in zip(A,later,strict=True):
            check(v*first<=second<=first)
        for idx,factor in enumerate((S,T,S)):
            check(A[idx]<=later[idx+1]<=factor*A[idx])
    print("PASS both slope limits, exact dimmer construction at 10% and U=84151/9900")


if __name__=="__main__":
    prove()
