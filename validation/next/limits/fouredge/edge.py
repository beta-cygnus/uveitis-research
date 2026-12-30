"""Filter possible ordered Mdx rosters by simultaneous fixed-gain contrast inequalities."""
from fractions import Fraction as F
from math import lcm
from itertools import product,combinations
from bisect import bisect_right
from pathlib import Path
import sys
import argparse

from cap import E, H, L, W, envelope

SLOPES=(145,130,160,120,180,135,140,150,155,170,200,240,300,100,125)
ALL=tuple(combinations(range(1,17),5))
SIGNED=((5,6,7,15,16),(9,10,11,12,14))


def charts(data,second):
    m,_,printed=data
    a={(w,j):envelope(data,second,w,"a",j) for j in range(2) for w in (8,12)}
    b=[envelope(data,second,8,"b",j) for j in range(2)]
    def tick(w,wave):
        z=m[w,wave,"A"]
        return F(z["top_y"]),F(z["bottom_y"])
    def chart_a(w,i,j):
        top,bot=tick(w,"a")
        signed=F((H-L)*(i-j),5*W)
        hi=100 if w==8 else 50
        total=a[w,0](i)+a[w,1](j)
        return min(signed*hi-200*(total-signed*(top+x))/(bot+y-top-x)
                   for x,y in product((-E,E),repeat=2))
    def average(i):
        return F(i*H+(5-i)*L,5*W)
    top,bot=tick(8,"b")
    def chart_b(i,j):
        def upper(gamma):
            # Mean terms plus a bound on the centered contributions.
            coeff=F(H-L,W)
            center=b[0](i,gamma)+b[1](j,gamma)
            slope=F(500,1)/(bot-top+(-2*E if center>=0 else 2*E))
            adjust=F(gamma,10)*coeff
            r,v=printed[8]
            return ((average(i)-adjust)*(r+F(1,20))-(average(j)-adjust)*(v-F(1,20))
                    +coeff*slope*center)
        return min(upper(gamma) for gamma in (0,2,4))
    return {(i,j):(chart_a(12,i,j)-20*(average(i)+average(j)),chart_a(8,i,j)-chart_b(i,j))
            for i,j in product(range(6),repeat=2)}


def rosters():
    by_id={x:0 for x in range(1,17)}
    for idx,arm in enumerate(ALL):
        for x in arm:by_id[x]|=1<<idx
    result=[]
    for arm in ALL:
        mask=(1<<len(ALL))-1
        for x in arm:mask&=~by_id[x]
        result.append(mask)
    return result


def ordered(data):
    """Bit masks for exactly the rosters below a given score."""
    scores, masks=[],[0]
    for k,i in sorted((v,i) for i,v in enumerate(data)):
        scores.append(k)
        masks.append(masks[-1]|(1<<i))
    return lambda limit:masks[bisect_right(scores,limit)]


def surviving(ch, controls, slopes=SLOPES):
    base={i:pair for (name,i),pair in controls.items() if name=="Mdx"}
    scale=lcm(*(v.denominator for row in base.values() for v in row))
    starts={i:(int(a*scale),int(p*scale)) for i,(a,p) in base.items()}
    signed=rosters()
    positive=signed[:]
    assert sum(x.bit_count() for x in signed)==2018016
    for num in slopes:
        lam=F(num,100)
        factor=5*W*scale*lam.denominator
        scaled={i:(x*lam.denominator,y*lam.numerator) for i,(x,y) in starts.items()}
        q={i:x-y for i,(x,y) in scaled.items()}
        ordered_q=sorted(q.values(),reverse=True)
        constants={}
        for (i,j),(a,p) in ch.items():
            weights=sorted([H-W]*i+[L-W]*(5-i)+[W-H]*j+[W-L]*(5-j)+[0]*6)
            c=(a+lam*p)*factor
            # Positive global lower bound prunes this count pair everywhere.
            if c+sum(x*y for x,y in zip(weights,ordered_q))>0:continue
            # Floor toward a safe lower bound. One unit here is 1/factor uV.
            constants[i,j]=(c//1,((a+lam*ch[5,j][1])*factor)//1)
        if not constants:
            return [0]*len(ALL),[0]*len(ALL)
        # V enters with the opposite sign. Assign its highest scores to H.
        js=sorted({j for i,j in constants})
        vrows=[sorted(q[x] for x in arm) for arm in ALL]
        index={j:ordered([(W-L)*sum(seq)-(H-L)*sum(seq[5-j:]) for seq in vrows]) for j in js}
        choices={i:list(combinations(range(5),5-i)) for i,j in constants}
        for idx,arm in enumerate(ALL):
            if not signed[idx]:continue
            scores=[q[x] for x in arm]
            total=(H-W)*sum(scores)
            desc=sorted(scores,reverse=True)
            mask=mask_nonnegative=0
            for (i,j),(c,d) in constants.items():
                bound=total-(H-L)*sum(desc[:5-i])+c
                maybe=index[j](-bound)
                mask|=maybe
                if not (positive[idx]&maybe):continue
                # For fixed R membership of the low-gain block, combine two
                # lower bounds before minimizing over all such memberships.
                best=min(max(c+total-(H-L)*sum(scores[m] for m in low),
                             d+total-(H-L)*sum(scaled[arm[m]][0] for m in low))
                         for low in choices[i])
                mask_nonnegative |= index[j](-best)
            signed[idx]&=mask
            positive[idx]&=mask_nonnegative
    return signed,positive


def unpack(data):
    for arm,mask in zip(ALL,data):
        while mask:
            hit=mask&-mask
            yield arm,ALL[hit.bit_length()-1]
            mask-=hit


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[4])
    args=parser.parse_args()
    sys.path.insert(0,str(args.root.resolve()/"validation/next/limits/mixedwitness"))
    import dots
    data,controls=dots.load(args.root.resolve())
    for second in (False,True):
        ch=charts(data,second)
        result=surviving(ch,controls)
        for label,x in zip(("signed","nonnegative"),result):
            print(1+int(second),label,sum(v.bit_count() for v in x),SIGNED in set(unpack(x)))


if __name__=="__main__":
    main()
