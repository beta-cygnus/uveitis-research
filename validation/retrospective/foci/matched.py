"""Paired contrasts using only aggregate flags. Optional re-read of original PDFs."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from statistics import mean, median
from check import GROUPS, need, read_pdfs

# Group counts of (fewer foci, thinner since day 30, thinner since baseline).
# 1 exposed only, 2 sham only, 3 both, 0 neither.
FLAGS = (
    {(1,1,3):1,(1,0,0):1,(2,0,0):1,(2,3,2):1},
    {(2,3,3):2,(2,3,2):1,(3,3,3):1},
    {(2,0,2):1,(2,3,3):1,(2,1,3):1,(2,0,0):1},
)
# The two arrays give the sum over four animals and the printed mean,
# both in tenths. Order per condition is baseline, day 30, day 90.
TOTALS = ((2667,2539,2611,2727,2747,2789),(2460,2405,2303,2478,2537,2385),
          (2583,2010,2133,2578,2664,2556))
PRINT = ((667,635,653,682,685,700),(615,601,576,619,634,596),
         (646,518,533,645,666,640))


def groups():
    for table, old in zip(FLAGS,GROUPS):
        animals = list(Counter(table).elements())
        need(Counter((x,y) for x,y,z in animals)==old, 'Group agreement')
        yield animals


def contrast(rows, k):
    cells = Counter((bool(v[0]&b),bool(v[k]&b)) for v in rows for b in (1,2))
    return F(cells[1,1],cells[1,0]+cells[1,1])-F(cells[0,1],cells[0,0]+cells[0,1])


def matched(rows, k):
    return Counter((bool(t[k]&t[0]),bool(t[k]&(3-t[0]))) for t in rows if t[0] in (1,2))


def from_documents(paths):
    observed = read_pdfs(*paths)
    pairs = {}
    sums = [[0]*6 for _ in range(3)]
    for a,g,side,h,j,u,v,w in observed:
        eye = int(side=='exposed')
        for i,x in enumerate((u,v,w)):
            sums[g-1][3*eye+i] += x
        pairs.setdefault((a,g),{})[2-eye] = (j<h,w-v,w-u)
    need(tuple(map(tuple,sums))==TOTALS,'ONL sums')
    counts = [Counter() for _ in range(3)]
    delta = ([],[])
    for (_,g),r in pairs.items():
        flags = tuple(sum(b for b,row in r.items() if (row[k] if not k else row[k]<0))
                      for k in range(3))
        counts[g-1][flags]+=1
        first=flags[0]
        if first in (1,2):
            for k in (1,2):
                delta[k-1].append(r[first][k]-r[3-first][k])
    need(tuple(counts)==FLAGS,'Alternative reference and pair flags')
    for x,target in zip(delta,[(214,1,-53,254),(-576,-46,-158,31)]):
        need((sum(x),median(x),min(x),max(x))==target,'Matched differences')
        loo = [(sum(x)-v)/100 for v in x]
        print('Continuous µm from PDFs, mean, median, omit one range',mean(x)/10,median(x)/10,min(loo),max(loo))


def main():
    cli=ArgumentParser()
    cli.add_argument('--source',nargs=2)
    opt=cli.parse_args()
    rows = [r for block in groups() for r in block]
    need(len(rows)==12 and sum((r[1]^r[2]).bit_count() for r in rows)==5,'Direction switches')
    need(all(r[0]&r[1]&~r[2]==0 for r in rows),'Joint decreases also below baseline')
    need(contrast(rows,1)==F(10,143) and contrast(rows,2)==F(45,143),'Pooled differences')
    main_cells=matched(rows,1)
    early_cells=matched(rows,2)
    need(main_cells=={(1,1):5,(0,0):4,(1,0):1,(0,1):1} and
         early_cells=={(1,1):5,(0,0):3,(1,0):3}, 'Paired counts')
    need(contrast(rows[:4]+rows[8:],1)==0,'Remove group 2')
    leave=[contrast(rows[:i]+rows[i+1:],1) for i in range(12)]
    need((min(leave),max(leave))==(F(-1,60),F(1,6)), 'Remove an animal')
    need(Counter((d>0)-(d<0) for d in leave)=={1:10,0:1,-1:1}, 'Removal signs')
    # Four rows can each vary by half a tenth and so can the summary mean.
    # Intersection is impossible if |observed sum - 4 * reported mean| > 4 tenths.
    disagree=[(g+1,j,tot/40,m/10) for g,(s,p) in enumerate(zip(TOTALS, PRINT))
              for j,(tot,m) in enumerate(zip(s,p)) if abs(tot-4*m)>4]
    need(disagree==[(1,4,68.675,68.5),(1,5,69.725,70.0),(3,1,50.25,51.8)], 'Rounded means')
    print('PASS matched counts',main_cells,early_cells,'S2 columns',disagree)
    if opt.source:
        from_documents(opt.source)
    else:
        print('Group flags and means only. Recompute continuous contrasts with --source.')


if __name__=='__main__':
    main()
