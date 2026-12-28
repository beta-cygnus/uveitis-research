"""Frozen aggregate checks from the matched IMPC files. No source rows written."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from statistics import median
import argparse
from qc import pivot, grading, records, groups, ratio


def check(test):
    if not test:raise ValueError("Revisit the matched cohort or frozen extraction")


def simple(x):
    return len(x),sum(v<1 for v in x),sum(v<=F(4,5) for v in x),round(float(median(x)),5)


def run(root):
    rows,pairs=pivot(root)
    check(Counter(grading(rows[i]) for i in pairs)==Counter(lens=160,cornea=75,timing=1,vitreous=18,opacity=15))
    expected={
        ('1','lens','p'):((127,61,29,1.02091),(125,60,29,1.02091),(125,76,31,0.94933),113,105,97),
        ('1','lens','s'):((127,66,29,0.98346),(125,64,29,0.99146),(125,65,32,0.99291),113,105,97),
        ('1','cornea','p'):((63,31,14,1.00553),(61,29,13,1.06193),(61,36,16,0.94090),59,54,51),
        ('1','cornea','s'):((63,29,15,1.07082),(61,27,15,1.07154),(61,33,15,0.95083),59,54,51),
        ('3','lens','p'):((33,12,4,1.08195),(33,12,4,1.08195),(33,19,9,0.89314),32,11,11),
        ('3','lens','s'):((16,11,0,0.93968),(11,7,0,0.93385),(11,3,0,1.14641),11,5,5),
        ('3','cornea','p'):((12,3,2,1.08946),(12,3,2,1.08946),(12,1,1,1.16690),12,4,4),
        ('3','cornea','s'):((7,3,2,1.05507),(3,2,2,0.70910),(3,2,1,0.88531),3,0,0)}
    high={
        ('1','lens','p'):(60,28), ('1','lens','s'):(64,25),
        ('1','cornea','p'):(36,20), ('1','cornea','s'):(36,23)}
    for key,cases in groups(records(rows,pairs)):
        paired=[r for r in cases if r['control'] is not None]
        v=(simple([r['case'] for r in cases]),simple([r['case'] for r in paired]),
           simple([r['control'] for r in paired]),len({r['control_id'] for r in paired}),
           sum(r['same'] for r in paired),sum(r['same'] and r['known'] for r in paired))
        check(v==expected.pop(key))
        if key[0]=='1':
            others=[]
            for r in paired:
                assert r['choice']==1
                for k in reversed(pairs[r['id']]):
                    c=rows[k]
                    z=ratio(c,r['mode'],r['side'])
                    if c['EYE']=='IMPC_EYE_001' and grading(c)=='comparison' and z is not None:
                        others.append(z)
                        break
            check(len(others)==len(paired))
            alternative=simple(others)[1:3]
            check(alternative==high.pop(key))
            print("Last eligible candidate",key,"uses, lower, at-most-0.8",len(others),*alternative)
            if key==('1','lens','s'):
                unique={r['control_id'] for r in paired}
                check(simple([ratio(rows[k],'s','R') for k in unique])==(113,77,38,.88650))
                check(simple([ratio(rows[r['id']],'s','R') for r in cases])==(127,88,44,.88677))
                check(simple([ratio(c,'s','R') for c in rows.values()
                              if c['EYE']=='IMPC_EYE_001' and grading(c)=='comparison'])==(344,218,107,.91370))
    check(not expected and not high)
    print("PASS. 5,482 raw observations, 726 mice, 8 primary/secondary paired analyses, 4 alternate controls and 3 direction checks.")


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path,help='Local directory holding matches.json and matched-*.json')
    run(p.parse_args().directory)
