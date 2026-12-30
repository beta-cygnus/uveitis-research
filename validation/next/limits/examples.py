"""Generate synthetic per-eye illustrations from the exact Mdx constructions."""
from pathlib import Path
from fractions import Fraction as F
from mixedwitness import witness as w
import json

HERE=Path(__file__).resolve().parent
def examples():
    data,controls,corners=w.load(HERE.parents[2])
    case=w.CASES[1]
    base=w.roster(case,controls)
    demos={}
    for week in (8,12):
        chart=tuple(zip(corners(data,week,1,0)[0][0],data[2][week]))
        signals=w.construct(case,base,chart,F('0.18'))
        w.verify(case,base,chart,signals)
        rows=['group,animal,eye,a0,b0,a1,b1']
        for g,group,dates in zip('RV',base,signals):
            for i,(a,p,_,_) in enumerate(dates):
                a0,p0=group[i//2]
                nums=[f'{float(x):.6f}' for x in (a0,a0+p0,a,a+p)]
                rows.append(','.join([g,g+str(i//2+1),'LR'[i%2],*nums]))
        demos['mdx'+str(week)]='\n'.join(rows)
    return json.dumps(demos,separators=(',',':'))
if __name__=='__main__':
    print(examples())
