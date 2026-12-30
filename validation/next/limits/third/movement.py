"""Necessary change in reciprocal gain across weeks 8 and 12, all paired assignments."""
import argparse
from fractions import Fraction as F
from math import comb
from pathlib import Path
from statistics import mean
import sys


def denominator(data, starts, e, second):
    marks, bars, _ = data
    src = bars if second else marks
    top,bot = (F(marks[12,"a","A"][k]) for k in ("top_y","bottom_y"))
    # Sum of the two group averages. Ten distinct control mice, five per group.
    upper = sum(sorted(starts)[-10:])/5
    minima = []
    for key in "AB":
        y = sorted(F(src[12,"a",key]["y"+str(k)]) for k in range(1,11))
        if not top+2*e < y[0] <= y[-1] < bot-2*e:
            raise ValueError("Need interior ordinates for the common tick bounds")
        minima.append(min(starts)+50-200*(mean(y[-2:])-top+2*e)/(bot-top))
        upper += 50-200*(mean(y)-top-2*e)/(bot-top)
    if minima[0]<=20 or minima[1]<=-20 or upper<=0:
        raise ValueError("Cannot cancel the two 20 uV terms")
    return upper, minima


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[4])
    root=cli.parse_args().root.resolve()
    base=root/"validation/next/limits"
    sys.path[:0]=[str(base/"third"),str(base/"mixedwitness")]
    import dots, history
    data, controls=dots.load(root)
    print("pixels panel reading B_lower_uV sum_upper_uV min_R_uV min_V_uV necessary_max_delta_h")
    for e,claim in ((2,F("0.00928")),(3,F("0.00104"))):
        results=[]
        total=0
        for name in ("DMDnull","Mdx2cv","Mdx5cv","Mdx"):
            starts=[a for (panel,_),(a,p) in controls.items() if panel==name]
            n=len(starts)
            total+=comb(n,5)*comb(n-5,5)
            lam=F("1.45") if name=="Mdx" else F(2)
            for second in (False,True):
                margin=history.support(dots,data,controls,name,F("1.15"),F(e),lam,None,second)
                high,mins=denominator(data,starts,e,second)
                results.append(margin/high)
                print(e,name,1+int(second),*(f"{float(x):.9f}" for x in (margin,high,*mins,results[-1])))
        rounded={2:[4050,4155,2349,2459,4023,4121,928,1013],
                 3:[2986,3092,1260,1368,3045,3143,104,188]}
        if [x*100000//1 for x in results]!=rounded[e]:
            raise ValueError("Published panel bounds")
        if total!=6070680 or not claim<=min(results)<claim+F("0.00001"):
            raise ValueError("Coverage or conservative movement bound")
        print("PASS",total,"splits, both readings, at least",f"{float(claim):.5f}")


if __name__=="__main__":
    main()
