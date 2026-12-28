"""Existing-eye structural records and anonymous printed trace pairs. Offline, no patient records."""
import argparse
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import product, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHANNELS = ('DA0.01','DA10','LA5','LA5_30Hz')
SCENARIOS = {
    'text_link': (True,set()),
    'text_link_omit8': (True,{8}),
    'text_link_omit8_12': (True,{8,12}),
    'no_key_omit8': (False,{8}),
}


def read(file):
    with (HERE/file).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def eyes():
    rows = read('eyes.csv')
    cases = {int(r['case_id']):r for r in rows}
    check(len(rows)==len(cases)==10,'Expected 10 cases')
    check([k for k,v in cases.items() if v['fig3_key']]==[12] and cases[12]['fig3_key']=='B5',
          'Check the explicit case key')
    check({k for k,v in cases.items() if v['other_operated']=='1'}=={8},'Bilateral case')
    return cases


def metrics():
    pairs = {}
    for r in read('marks.csv'):
        key = r['row'],r['channel']
        height = F(r['start_y']) - F(r['peak_y'])
        span = F(r['tick_bottom']) - F(r['tick_top'])
        check(height>8 and span>8,'Nonpositive denominator under stress')
        roles = pairs.setdefault(key,{})
        check(r['role'] not in roles,'Duplicate trace')
        roles[r['role']] = height,span
    expected = set(product((g+str(i) for g in 'AB' for i in range(1,6)),CHANNELS))
    check(set(pairs)==expected,'Curve grid')
    observed = {}
    for key,roles in pairs.items():
        (x,p),(y,q) = roles['index'],roles['fellow']
        check(abs(p-q)<=1,'Check vertical display scale')
        observed[key] = x,y,p,q
    return observed


def band(values,radius):
    """Rectangular sensitivity to both trace ordinates and both tick-span endpoints."""
    x,y,p,q = values
    r = 2*F(radius)
    check(0<=r<min(values),'Invalid stress')
    return (x-r)*(q-r)/((y+r)*(p+r)), (x+r)*(q+r)/((y-r)*(p-r))


def ratio_table(values):
    yield 'row,channel,index_px,fellow_px,index_span,fellow_span,raw,normalized,lo1,hi1,lo2,hi2,lo4,hi4'.split(',')
    for row in sorted({r for r,k in values}):
        for channel in CHANNELS:
            v = values[row,channel]
            points = [v[0]/v[1],band(v,0)[0],*(e for rad in (1,2,4) for e in band(v,rad))]
            yield [row,channel,*(f'{float(a):g}' for a in v),*(f'{float(r):.6f}' for r in points)]


def records(cases):
    yield ['scope','blur_d5','n','clear_from_14_or_earlier','atrophy_d28','marked_onl_d28','leak_d28']
    for name,skip in [('all',set()),('omit12',{12}),('omit8',{8}),('omit8_12',{8,12})]:
        for status in ('0','1','either'):
            part = [r for c,r in cases.items() if c not in skip and status in ('either',r['blur_d5'])]
            yield [name,status,len(part),sum(int(v['clear_since_day'])<=14 for v in part),
                   sum(int(v['atrophy_d28']) for v in part),sum(v['onl_d28']=='marked' for v in part),
                   sum(int(v['leak_d28']) for v in part)]


def eligible_assignments(cases,group,linked):
    group_ids = tuple(sorted(k for k,r in cases.items() if r['group']==group))
    check(len(group_ids)==5,'Expected five eyes per panel')
    for perm in permutations(group_ids):
        if not linked or group=='A' or perm[4]==12:
            yield perm


def flags(values,channel,limit,radius):
    use = CHANNELS if channel=='all4' else (channel,)
    out = {}
    for group in 'AB':
        rows = [group+str(i) for i in range(1,6)]
        out[group] = [(all(band(values[row,k],radius)[1]<limit for k in use),
                       all(band(values[row,k],radius)[0]<limit for k in use)) for row in rows]
    return out


def bounds(assignments,eligible,low):
    # One common case order for all four conditions. Group results separate.
    lower = upper = 0
    for g in 'AB':
        little,big = 5,0
        for p in assignments[g]:
            certain = possible = 0
            for k,(a,b) in zip(p,low[g],strict=True):
                if k in eligible:
                    certain += a
                    possible += b
            little = min(little,certain)
            big = max(big,possible)
        lower += little
        upper += big
    return lower,upper


def assignment_table(cases,values):
    yield ('scenario,channel,limit,radius,n,assignments,low_min,low_max,atrophy_low_min,'
           'atrophy_low_max,blur_atrophy_low_min,blur_atrophy_low_max').split(',')
    atrophy = {i for i,r in cases.items() if r['atrophy_d28']=='1'}
    blur = {i for i,r in cases.items() if r['blur_d5']=='1'}
    for scenario,(link,omit) in SCENARIOS.items():
        perms = {g:list(eligible_assignments(cases,g,link)) for g in 'AB'}
        n = len(perms['A'])*len(perms['B'])
        eligible = set(cases)-omit
        for chan,limit,rad in product((*CHANNELS,'all4'),(F(4,5),F(1)),range(3)):
            low = flags(values,chan,limit,rad)
            intersections = [eligible,eligible&atrophy,eligible&atrophy&blur]
            yield [scenario,chan,str(float(limit)),rad,len(eligible),n,
                   *(v for key in intersections for v in bounds(perms,key,low))]


def trace_summary(values):
    yield ['radius','largest_lower_limit','smallest_upper_limit','largest_upper_limit','common_ratio_possible']
    for rad in (0,1,2,3,4):
        points = [band(values['B5',ch],rad) for ch in CHANNELS]
        a,b = max(x[0] for x in points),min(x[1] for x in points)
        yield [rad,f'{float(a):.6f}',f'{float(b):.6f}',f'{float(max(x[1] for x in points)):.6f}',int(a<=b)]


def replay(write=False):
    cases,values = eyes(),metrics()
    for file,rows in [('readings.csv',ratio_table(values)),('structure.csv',records(cases)),
                      ('limits.csv',assignment_table(cases,values)),('common.csv',trace_summary(values))]:
        out = StringIO()
        csv.writer(out,lineterminator='\n').writerows(rows)
        path = HERE/file
        if write:
            path.write_text(out.getvalue(),encoding='utf8',newline='\n')
        check(path.read_text(encoding='utf8')==out.getvalue(),'Mismatch '+file)
        print('PASS',file,len(out.getvalue().splitlines())-1,'rows')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write',action='store_true',help='Rebuild derived tables')
    replay(cli.parse_args().write)
