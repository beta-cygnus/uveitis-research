"""Exact bracket for the two-pixel, two-mouse week-10 omission in Shayan Fig. 4B."""
import argparse
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean

from omit import AXIS, load, need

E = 2
PAIRS = tuple(combinations(range(10), 2))


def pairings(ids):
    if not ids:
        yield []
    else:
        for j in range(1,len(ids)):
            for rest in pairings(ids[1:j]+ids[j+1:]):
                yield [(ids[0],ids[j])] + rest


def assess(data):
    bars, _, second = data
    cells = {q:bars[10,q] for q in ('DA','DB','LA','LB')}
    for arm,expected in [('A',(1175,1193)), ('B',(F('1130.5'),F('1162.5')))]:
        y,t,b,_ = cells['D'+arm]
        need(y == second[10,arm] and (t,b) == expected,'Week 10 readings')
    y = cells['DA'][0]
    def remove(rows,p):
        return [v for i,v in enumerate(rows) if i not in p]
    need(mean(y[8:])-E > 1195+3*11,'Two highest rows prohibited by caps')
    need(min(mean(remove(y,p))-E for p in PAIRS if p not in ((8,9),(7,9))) ==
         F('1173.875'),'Other Reg omissions')
    need(mean(remove(y,(7,9)))-E == F('1173.125') and
         mean([y[7],y[9]])+E == F('1220.5'),'Remaining Reg bounds')
    z = cells['DB'][0]
    need(max(mean(remove(z,p))+E for p in PAIRS if p != (0,1)) ==
         F('1161.5'),'Other Vit omissions')
    # All possible retained bilateral assignments for the two remaining cases.
    r = remove(y,(7,9))
    v = z[2:]
    checks = 0
    for pairs in pairings(tuple(range(8))):
        lows = sorted((mean([r[i],r[j]])-E for i,j in pairs),reverse=True)
        highs = [mean([v[i],v[j]])+E for i,j in pairs]
        need(lows[0] >= F('1185.5') and sum(lows[:2]) >= F('2356.5'),'Reg majorization')
        need(min(highs) <= 1151,'Vit small pair')
        checks += 1
    need(checks == 105,'All partitions')
    light = max(mean(remove(cells['LA'][0],p))+E for p in PAIRS) - min(
        mean(remove(cells['LB'][0],p))-E for p in PAIRS)
    need(light == F('25.25'),'Light maximum')
    return cells


def reg(m):
    floor = ((m-F('1185.5'))**2 + (m-1171)**2 + 2*(m-F('1178.25'))**2)/20
    return (m-1173)*(F('0.6')*m+F('488.2')-1173) - floor


def vit(m):
    return (m-1151)**2 / 15 + (m-F('1146.5'))**2 - 18**2


def bracket(f,start,end):
    a,b = F(start), F(end)
    need(f(a)<0<f(b),'Increasing root interval')
    for _ in range(40):
        m = (a+b)/2
        if f(m) < 0:
            a = m
        else:
            b = m
    return a,b


def witness(cells,r,v):
    # Each list begins with the omitted mouse. All numbers index sorted dots.
    matches = {'DA':[(7,9),(0,8),(1,6),(2,5),(3,4)],
               'DB':[(0,1),(2,9),(3,8),(4,7),(5,6)],
               'LA':[(0,1),(2,8),(3,7),(4,6),(5,9)],
               'LB':[(8,9),(0,4),(1,7),(2,5),(3,6)]}
    m = {}
    for key,pairs in matches.items():
        y,top,bot,zero = cells[key]
        need(sorted(i for p in pairs for i in p)==list(range(10)),'Partition')
        old = [mean([y[i],y[j]]) for i,j in pairs]
        if key=='DA':
            new = [F('1220.5'),F('1185.5'),F(1171)] + [2*r-F('1178.25')]*2
        elif key=='DB':
            new = [5*F('1146.5')-4*v] + [(4*v-1151)/3]*3 + [F(1151)]
        else:
            sign = 1 if key=='LA' else -1
            new = [a+sign*(E if i else -E) for i,a in enumerate(old)]
        need(all(abs(a-b)<=E for a,b in zip(old,new)),'Common shift for each pair')
        mu = mean(new)
        var = sum((x-mu)**2 for x in new)/20
        width = (bot-top)/2
        room = E - abs(mu-(bot+top)/2)
        need(0<=room<=width and (width-room)**2<=var<=(width+room)**2,'Original caps')
        t,b,hi,lo = map(F,AXIS[10,key[0]])
        shift = -E if key[0]=='D' else E
        t,b = t+shift,b-shift
        scale = (hi-lo)/(b-t)
        need(abs(t+hi/scale-zero)<=1,'Shared axis zero')
        m[key] = hi-scale*(mean(new[1:])-t)
    return m['DB']-m['DA']-m['LB']+m['LA']


def check(root):
    cells = assess(load(root))
    a,b = bracket(reg,'1173.125','1173.875')
    c,d = bracket(vit,'1164','1164.5')
    lower = (a-d)*600/F('252.3') - F('25.25')*200/F('244.3')
    upper = witness(cells,b,c)
    need(F('1.51637753') < lower < upper < F('1.51637754'),'Certified interval')
    print('Week 10, two omissions, two pixels. Minimum between',float(lower),
          'and',float(upper),'µV')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3])
    check(cli.parse_args().root)
