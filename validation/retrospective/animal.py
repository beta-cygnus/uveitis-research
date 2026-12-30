"""Recheck which b-wave change is larger using one same-eye baseline per signal."""
import argparse
from collections import Counter
import csv
from datetime import date
from fractions import Fraction as F
from io import StringIO
from itertools import product
from statistics import median
from assignment import HERE, ROOT, need

SOURCE = ROOT/'validation/next/pig'
FIELDS = ('animal','step','days','dark_change_uv','light_change_uv','dark_minus_light_uv',
          'dark_minus_light_pp','raw_direction','relative_direction','review')
END = F('0.005')


def read(f):
    with (SOURCE / f).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))


def diffs(v):
    x,y,t,u = v
    need(min(v)>0, 'Relative change needs positive amplitudes here')
    return y-x-u+t, 100*(y/x-u/t)


def sign(x):
    return (x>0)-(x<0)


def results():
    series = {}
    eyes = set()
    keylist = [('DA',s) for s in range(1,7)] + [('LA',1)]
    for row in read('printed.csv'):
        if row['eye']!='OD' or row['label'] not in ('Single','Single 1Hz'):
            continue
        k = (row['animal'],row['adapt'],int(row['step']),row['visit'])
        need(k not in series and (row['label']=='Single') == (k[1]=='DA'), 'Step / key')
        eyes.add(k[0])
        series[k] = (F(row['b_uv']),date.fromisoformat(row['day']))
    need(len(eyes)==12 and set(series)=={(i,m,s,d) for i in eyes for m,s in keylist
                                        for d in ('base','later')}, 'Eligible roster')
    rows = []
    for i in sorted(eyes):
        for step in range(1,7):
            keys = [(i,m,s,d) for m,s in [('DA',step),('LA',1)] for d in ('base','later')]
            (x,y,t,u),dates = zip(*(series[k] for k in keys))
            days = (dates[1]-dates[0]).days
            need(dates[:2] == dates[2:] and days in (53,54), 'Same dates')
            vals = x,y,t,u
            r,p = diffs(vals)
            corners = [diffs(tuple(v+m for v,m in zip(vals,z)))
                       for z in product((-END,END),repeat=4)]
            need(all(sign(a)==sign(r)!=0 and sign(b)==sign(p)!=0 for a,b in corners),
                 'Printed precision could affect order')
            flag = 'a_orientation' if i=='B422' else 'timing' if i=='B435' and step==1 else ''
            rows.append((i,step,days,y-x,u-t,r,p,sign(r),sign(p),flag))
    return rows


def output(rows):
    f = StringIO(newline='')
    w = csv.writer(f,lineterminator='\n')
    w.writerow(FIELDS)
    for row in rows:
        w.writerow([*row[:3], *(format(float(x),'.2f') for x in row[3:7]), *row[7:]])
    return f.getvalue()


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    rows = results()
    changed = [r for r in rows if r[7]!=r[8]]
    need(Counter(r[2] for r in rows)=={53:12,54:60}, 'Visits')
    expected = [(4,4,0,4),(8,2,0,2),(10,0,0,2),(10,0,0,2),(10,0,1,1),(9,0,2,1)]
    kinds = [(1,1),(1,-1),(-1,1),(-1,-1)]
    for s in range(1,7):
        subset = [r for r in rows if r[1]==s]
        counts = Counter((r[7],r[8]) for r in subset)
        need(tuple(counts[k] for k in kinds)==expected[s-1], 'Direction counts')
        print(s,expected[s-1],*[round(float(median(r[k] for r in subset)),3) for k in (5,6)])
    need(len(changed)==9 and len({r[0] for r in changed})==8 and all(not r[-1] for r in changed),
         'Repeat decisions')
    tissue = {r['animal'] for r in read('histology.csv') if r['eye']=='OD'}
    need(tissue=={'B416','B417','B426'}<=set(r[0] for r in changed),'Three shared right eyes')
    for excluded, target in ((set(),(31.635,-20.790)),({'B422','B435'},(31.635,-27.272))):
        subset = [r for r in rows if r[1]==1 and r[0] not in excluded]
        need(tuple(round(float(median(r[k] for r in subset)),3) for k in (5,6))==target,
             'Step 1 medians')
    print('PASS 9 of 72 order changes in 8 of 12 right eyes, all 1152 display corners')
    file=HERE/'animal.csv'
    if args.write:
        file.write_bytes(output(rows).encode('utf-8'))
    need(output(rows)==file.read_text(encoding='utf-8'),'Derived table')


if __name__=='__main__':
    main()
