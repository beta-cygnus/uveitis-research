"""Sharp week-10 sign transition for the SEM sensitivity model. See Radius.md."""
import argparse
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

from omit import AXIS, load, need
from sharp import assess, pairings


def polynomial(e):
    return 33*e**2 + 982*e - 2323


def exclude_others(cells):
    # assess() already checks the alternative omissions, raw light span,
    # and forced Reg-high and Vit-low pairs at two pixels. Increase to E.
    E = F('2.203')
    r, v = F('1173.28'), F('1164.39')
    need(F('1173.875')-(E-2)>r and F('1161.5')+(E-2)<v,'Other omissions')
    cap = 1175-E
    need((F('1187.5')-E-r)**2/15 >
         (r-cap)*(F('0.6')*r+F('0.4')*(F('1218.5')+E)-cap),'Reg')
    need((v-1149-E)**2/15+(v-F('1146.5'))**2 > (16+E)**2,'Vit')
    floor = (r-v)*600/(F('248.3')+2*E)-(F('21.25')+2*E)*200/(F('248.3')-2*E)
    need(floor > F('0.068'),'Every omission except the top Reg pair')
    y = cells['DA'][0]
    need(mean(y[8:])==1231,'Final Reg dots')
    for pairs in pairings(tuple(range(8))):
        z = sorted(mean([y[i],y[j]]) for i,j in pairs)
        need(z[0]+z[1]<=2340,'Two low retained means')
    return floor


def candidate(cells,e):
    # At the root, the DA Reg caps are exactly saturated. The other three
    # panels and both shared axes use fixed coordinates for the whole bracket.
    layout = {
        'DA':[(8,9),(0,7),(1,6),(2,5),(3,4)],
        'DB':[(0,1),(2,9),(3,8),(4,7),(5,6)],
        'LA':[(0,1),(2,8),(3,7),(4,6),(5,9)],
        'LB':[(8,9),(0,4),(1,7),(2,5),(3,6)]}
    m = {}
    for key,pairs in layout.items():
        y,t,b,zero = cells[key]
        top,bot,hi,lo = map(F,AXIS[10,key[0]])
        need(bot-top==F('248.3') and hi==-lo and hi==(300 if key[0]=='D' else 100)
             and abs((top+bot)/2-zero)<1,'Axis check')
        need(sorted(i for p in pairs for i in p)==list(range(10)),'Partition')
        old = [mean([y[i],y[j]]) for i,j in pairs]
        if key=='DA':
            new = [1231-e] + [F('1174.5')-e/2]*2 + [1170+e]*2
        elif key=='DB':
            v = F('1164.3')
            new = [5*F('1146.5')-4*v] + [(4*v-1151)/3]*3 + [F(1151)]
        else:
            s = 1 if key=='LA' else -1
            new = [x+s*(2 if i else -2) for i,x in enumerate(old)]
        need(max(abs(x-z) for x,z in zip(old,new))<=e,'Pair shifts')
        mu = mean(new)
        var = sum((x-mu)**2 for x in new)/20
        half = (b-t)/2
        free = e-abs(mu-(t+b)/2)
        need(0<=free<half and var>=(half-free)**2,'Caps too narrow')
        if key=='DA':
            need(mu==1184 and var-(9+e)**2==-polynomial(e)/40,'Reg cap polynomial')
        else:
            need(var<=(half+free)**2,'Other caps')
        m[key] = mean(new[1:])
    C = ((m['DA']-m['DB'])*600/F('252.3') -
         (m['LA']-m['LB'])*200/F('244.3'))
    need(C<F('-0.45'),'Negative with fixed ticks')
    return C


def check(root):
    cells = assess(load(root))
    floor = exclude_others(cells)
    a,b = F('2.20255481'),F('2.20255482')
    need(polynomial(a)<0<polynomial(b),'Increasing root bracket')
    for e in (a,(a+b)/2,b):
        need((47-e)**2/16+(9-3*e)**2/80-(9+e)**2 ==
             -polynomial(e)/40,'Quadratic identity')
        candidate(cells,e)
    print('Other pair choices at 2.203 px give at least',float(floor),'µV')
    print('Threshold between',float(a),'and',float(b),'px. Feasible at upper end',
          float(candidate(cells,b)),'µV')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3])
    check(cli.parse_args().root)
