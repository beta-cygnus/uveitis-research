"""An explicit four-pixel fixed-gain sensitivity with mean and cap checks."""
import argparse
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("--limits",type=Path,default=HERE.parent)
p.add_argument("--write",action="store_true")
args=p.parse_args()
sys.path[:0]=[str(args.limits.resolve()),str(args.limits.resolve()/"verify")]
from contrast import ROOT, M, PAPER, WEEKS, need, save
from means import source

OBS,CAPS=source(ROOT)
C=F("81.675")
PX=F(4)


def pairings(xs):
    if not xs:
        yield ()
    else:
        for k in range(1,len(xs)):
            for rest in pairings(xs[1:k]+xs[k+1:]):
                yield ((xs[0],xs[k]),)+rest


def cap_info(w,wave,bar):
    rec=CAPS[wave,w,bar]
    top,bottom=F(rec["top"]),F(rec["bottom"])
    return (top+bottom)/2,(bottom-top)/2


def check_cap(w,wave,j,bar,y):
    """Translate all ten dots and try all possible bilateral means."""
    dots=OBS[wave,w,j][-1]["AB".index(bar)]
    shift=y-sum(dots)/10
    need(abs(shift)<=PX,"Dot outside range")
    center,half=cap_info(w,wave,bar)
    room=PX-abs(y-center)
    need(room>=0,"Cap center")
    for paired in pairings(tuple(range(10))):
        mice=[(dots[i]+dots[k])/2+shift for i,k in paired]
        var=sum((p-y)**2 for p in mice)/20
        if max(0,half-room)**2 <= var <= (half+room)**2:
            return shift,paired
    raise ValueError(f"No compatible SEM cap at {w} {wave} {j} {bar}")


def scenario(w,j):
    (bh,bl),bt,bb,_=OBS["b",w,j]
    (ah,al),at,ab,_=OBS["a",w,j]
    if w in PAPER:
        br,bv=PAPER[w]
        d=F("0.049")*(1 if w==8 else -1)
        br,bv=br+d,bv-d
        need(abs(d)<F("0.05"),"Rounding")
        by=[bt+(bh-y)*(bb-bt)/(bh-bl) for y in (br,bv)]
        at+=PX
        ab-=PX
    else:
        bt+=PX
        bb-=PX
        by=[M[w,"b",j,bar][2]+(F("3.45") if bar=="A" else -F("3.45")) for bar in "AB"]
        br,bv=[bh-(y-bt)*(bh-bl)/(bb-bt) for y in by]
    amid=sum(cap_info(w,"a",bar)[0] if w==12 else M[w,"a",j,bar][2] for bar in "AB")/2
    delta=(bv-br-C)*(ab-at)/(ah-al)
    ay=amid+delta/2,amid-delta/2
    ar,av=[ah-(y-at)*(ah-al)/(ab-at)for y in ay]
    r,v=br-ar,bv-av
    need(v-r==C,"Wrong group contrast")
    rows=[]
    for wave,bar in product("ab","AB"):
        i="AB".index(bar)
        y=(ay if wave=="a" else by)[i]
        t,b=(at,ab) if wave=="a" else (bt,bb)
        t0,b0,_=M[w,wave,j,bar]
        need(abs(t-t0)<=PX and abs(b-b0)<=PX,"Tick")
        shift,pairs=check_cap(w,wave,j,bar,y)
        rows.append((w,j,wave,bar,str(t),str(b),str(shift),str(y),
                     " ".join(f"{a+1}/{b+1}" for a,b in pairs)))
    for g in map(F,("1.10","1.15","1.20")):
        xr=F(100)
        xv=xr+C/(g-1)
        need(min(xr+r,xv+v)>0,"Final sign")
        need((xv+v)/g-xv==(xr+r)/g-xr,"Change mismatch")
    return rows


def necessary(w,readings):
    """Additional sensitivity using the necessary SEM midpoint condition."""
    def allowed(bar):
        lists=[OBS["a",w,j][-1]["AB".index(bar)]for j in readings]
        center=cap_info(w,"a",bar)[0]
        lower=max(sum(map(max,zip(*lists)))/10,center)-PX
        upper=min(sum(map(min,zip(*lists)))/10,center)+PX
        need(lower<=upper,"Empty interval")
        return lower,upper
    r,v=map(allowed,"AB")
    t,b,_=M[w,"a",1,"A"]
    steep=200/(b-t-2*PX)
    delta=r[1]-v[0] if w==8 else r[0]-v[1]
    need((delta>0)==(w==8),"Unexpected slope")
    return PAPER[w][1]-PAPER[w][0]-steep*delta


if __name__=="__main__":
    rows=[("week","reading","wave","bar","top","bottom","dot_shift","mean_y","rank_pairs")]
    for w,j in product(WEEKS,(1,2)):
        rows.extend(scenario(w,j))
    save(HERE/"witness.csv",rows,args.write)
    for js in ((1,),(2,),(1,2)):
        gap=necessary(8,js)-necessary(12,js)
        need(gap>0 and (gap>F("0.2"))==(len(js)==2),"Tightening")
        print("Reading",js,"minimum excess for exact b and rounded b",
              f"{float(gap):.5f}",f"{float(gap-F('0.2')):.5f}")
    print("PASS",len(rows)-1,"mean and SEM constraints")
