"""A tight example for an extra error at the signed peak in a sensitivity model."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import json
from pathlib import Path
from statistics import mean

import peak_floor
from sides import ROOT, build, recorded, need
from fourfit import check as prior, positive
load=peak_floor.dots.load

G=F("1.10")
H={"R":G,"V":1/G}
sign={"R":1,"V":-1}
ranks={"R":(5,3,14,12,6),"V":(8,13,10,7,2)}
order={"R":(0,7,1,2,3,9,4,8,5,6),"V":(0,3,1,6,2,7,4,8,5,9)}
inset=F("3.99999")


def initial(eyes):
    need(len(set(ranks['R']+ranks['V']))==10,"Disjoint starts")
    return {(s,q):mean(row[int(q=='b')] for i in ranks[s] for row in eyes['Mdx',i])
            for s,q in product(ranks,"ab")}


def source(builder,week):
    out=StringIO()
    with redirect_stdout(out):
        builder(ROOT,True)
    return {(row["arm"],row["slot"]):row for row in json.loads(out.getvalue())['rows']
            if row["week"]==week}


def chart(data,starts):
    marks,bars,printed=data
    originals={8:source(positive.build,8),12:source(prior.build,12)}
    def construct(w,move=F(0),verify=True):
        result={}
        ticks={}
        for s,q in product(ranks,"ab"):
            j=int(s=="V")
            key=w,q,"AB"[j]
            ref=marks[key]
            hi,lo=prior.RANGES[w,q]
            t,z=map(F,(ref["top_y"],ref["bottom_y"]))
            raw=[F(ref['y'+str(i)]) for i in range(1,11)]
            if w==8 and q=="a":
                top,bot=t+inset,z-inset
                ids=order[s]
                ys=[raw[i]+sign[s]*inset for i in ids]
            else:
                r=[originals[w][s,i] for i in range(10)]
                top,bot=F(r[0][q+"_top"]),F(r[0][q+"_bottom"])
                ids=[x[q+"_dot"] for x in r]
                ys=[F(x[q+"_y"])-(sign[s]*move if q=="a" else 0) for x in r]
            scale=(hi-lo)/(bot-top)
            result[s,q]=[hi-(y-top)*scale for y in ys]
            if not verify:
                continue
            need(ticks.setdefault(q,(top,bot))==(top,bot),"Common axis")
            need(sorted(ids)==list(range(10)),"Dot accounting")
            need(max(abs(y-raw[i]) for y,i in zip(ys,ids))<4 and top<min(ys)<=max(ys)<bot,"Dots")
            bar=bars[key]
            need(max(abs(t-top),abs(z-bot),abs(top+hi/scale-F(bar['zero'])))<4,"Tick or zero")
            if q=="b":
                need(abs(mean(result[s,q])-printed[w][j])<F('0.05'),"Printed rounding")
            mid=(F(bar['top'])+F(bar['bottom']))/2
            half=(F(bar['bottom'])-F(bar['top']))/2
            radius=4-abs(mid-mean(ys))
            sem2=sum((mean(ys[i:i+2])-mean(ys))**2 for i in range(0,10,2))/20
            need(radius>0 and max(0,half-radius)**2<sem2<(half+radius)**2,"SEM caps")
        return result

    def gap(changes,q):
        return sum(sign[s]*(H[s]*(starts[s,q]+mean(changes[s,q]))-starts[s,q]) for s in ranks)

    def peak(changes):
        return gap(changes,'a')-gap(changes,'b')

    w8=construct(8)
    E=peak(w8)/(2+sum(H.values()))
    raw=peak(construct(12))
    rate=peak(construct(12,F(1),False))-raw
    # Give both weeks the same reference-date errors and use zero peak
    # error at week 12. A shared translation per arm preserves the SEM.
    move=(2*E-raw)/rate
    w12=construct(12,move)
    need(peak(w12)==2*E,"Second peak change")
    values={8:w8,12:w12}
    A={w:gap(y,'a') for w,y in values.items()}
    D=max(A.values())/(2+sum(H.values()))
    shifts={w:(A[w]-2*D)/sum(H.values()) for w in A}
    need(all(abs(x)<20 for x in [D,*shifts.values()]),"Date-specific trough budget")
    return values,E,D,shifts,move


def replay(eyes,verbose=True):
    data,control=load(ROOT)
    values,E,D,U,move=chart(data,initial(eyes))
    need(F("3.1514529")<E<F("3.15146"),"Attaining example")
    floor=min(peak_floor.lower(data,control,p,G,F(4),r)[1]
              for p in set(k for k,i in control) for r in (False,True))
    need(floor<E and E-floor<F('0.00001'),"Independent floor")
    low=[]
    for w,changes in values.items():
        residual=[F(0),F(0)]
        for s in ranks:
            h,t=H[s],sign[s]
            for i,rank in enumerate(ranks[s]):
                alternatives=[]
                for swap in (0,1):
                    total=[F(0),F(0)]
                    for side in (0,1):
                        a0,b0=eyes['Mdx',rank][swap^side]
                        a=a0+changes[s,'a'][2*i+side]
                        b=b0+changes[s,'b'][2*i+side]
                        # Baseline trough error -t*D, peak error +t*E.
                        a_base=a0+t*D
                        b_base=b0+t*(D-E)
                        a_end=h*(a-t*U[w])
                        b_end=h*(b-t*U[w]+(t*E if w==8 else 0))
                        for x,y in ((a0,b0),(a,b),(a_base,b_base),(a_end,b_end)):
                            low.extend((x,y,y-x))
                        total[0]+=t*(a_end-a_base)/10
                        total[1]+=t*(b_end-b_base)/10
                    alternatives.append(tuple(total))
                need(alternatives[0]==alternatives[1],"Orientation")
                residual=[x+y for x,y in zip(residual,alternatives[0])]
        need(residual==[0,0],"Corrected mean differences")
    need(min(low)>1,"Positive waves and peaks")
    if verbose:
        print('Peak error per date, lower and upper',float(floor),float(E))
        print('Signed trough terms in R at 0,8,12',*[float(x) for x in (-D,U[8],U[12])])
        print('Week-12 translation in pixels',float(move),'lowest amplitude or peak',float(min(low)))
        print('PASS both dates with one fixed gain per group and all side orientations')
    return floor,E,D,U,move


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path)
    args=parser.parse_args()
    current=replay(recorded())
    if args.archive:
        need(current==replay(build(args.archive)),'Raw archive agreement')
