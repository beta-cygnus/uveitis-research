"""Post hoc test of a single paired gain per pair of calendar dates.

Keep distinct input shifts and response functions for every eye. Reuse the
adjacent-knot inequalities in smooth/exact.py and eliminate the input ratio,
rather than the gain. Intersections are exact intervals of g^4.
"""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction as F
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(ok,what):
    if not ok:
        raise ValueError(what)


def projection(rules,k,bright):
    # Q=q^k with k=2K, G=g^2. Constraints Q^a G^b <= r, a,b in {-1,0,1}.
    # If a is -1 and +1 for two constraints, multiply to eliminate Q.
    powers = {-1:[],0:[],1:[]}
    for (a,b),r in rules.items():
        powers[a].append((b,r))
    powers[1].append((0,F(3**k if bright else 1)))
    powers[-1].append((0,F(1 if bright else 3**k)))
    for b,r in powers[-1]:
        for j,t in powers[1]:
            powers[0].append((j+b,r*t))
    if any(b==0 and r<1 for b,r in powers[0]):
        return None
    # With observations at both visits, finite slope and bounded q,
    # both limits on G exist. Store G^2 to avoid square roots.
    low = max(r**(2//b) for b,r in powers[0] if b<0)
    high = min(r**(2//b) for b,r in powers[0] if b>0)
    return (low,high) if low<=high else None


def gain_set(exact,y,k,pct):
    spans = []
    for bright in (False,True):
        steps = [(j,t) for j in range(4) for t in ((0,1) if bright else (1,0))]
        def ordered(w):
            return [(exact.LEVELS[j],t,y[w,t,j]) for j,t in steps]
        a = exact.chain(ordered('a'),k,pct,7)
        b = ordered('b')
        for peak in range(8):
            terms = exact.combine(a,exact.chain(b,k,pct,peak))
            span = projection(terms,k,bright)
            if span:
                spans.append(span)
    merged = []
    for l,h in sorted(spans):
        if not merged or merged[-1][1]<l:
            merged.append([l,h])
        else:
            merged[-1][1] = max(h,merged[-1][1])
    return merged


def count(sets):
    # Closed intervals. A maximum overlap occurs at some left endpoint.
    candidates = {l for v in sets for l,h in v}
    return max((sum(any(l<=x<=h for l,h in v) for v in sets) for x in candidates),default=0)


def facts(pig):
    def read(file):
        with (pig/file).open(encoding='utf8',newline='') as f:
            return list(csv.DictReader(f))
    reports = {(r['animal'],r['visit']):r for r in read('reports.csv')
               if r['eye']=='OD' and r['adapt']=='DA'}
    days = {a:tuple(reports[a,v]['day'] for v in ('base','later')) for a,t in reports}
    vertices = {(r['animal'],r['visit'],int(r['step'])):int(r['ay'])
                for r in read('audit/markers.csv') if r['eye']=='OD' and r['adapt']=='DA'}
    original = {(r['animal'],r['slope'],r['gain'],int(r['pct'])):r['part']!='0'
                for r in read('smooth/ranges.csv')}
    require(len(original)==660 and len(days)==12,'roster')
    return reports,days,vertices,original


def proof(data,sets):
    # Date-pair conflict from shape constraints alone, without a slope cap.
    c = F(11,9)
    a,b = data['B416'],data['B433']
    require(a['b',0,1]>c*a['b',0,2],'B416 must already have declined at step 5')
    lo = a['b',1,3]/(c*a['b',0,2])
    upper_dim = c*b['b',1,2]/min(b['b',0,1],b['b',0,2])
    upper_bright = c*b['a',1,1]/b['a',0,1]
    hi = max(upper_dim,upper_bright)
    require(hi<lo and lo**4==sets['B416'][0][0] and hi**4==sets['B433'][-1][1],
            'B416 and B433 disjoint sharp limits')
    print(f'No shared gain: B416 needs >= {float(lo):.6f}, B433 <= {float(hi):.6f} (rounded).')
    a,b = data['B439'],data['B450']
    require(a['b',0,1]>c*a['b',0,3],'B439 descending by step 6')
    lower_dim = a['a',1,3]/(c*a['a',0,3])
    lower_bright = a['b',1,3]/(c*a['b',0,3])
    upper_dim = c*b['b',1,3]/min(b['b',0,2],b['b',0,3])
    upper_bright = c*b['a',1,2]/b['a',0,2]
    lo,hi = min(lower_dim,lower_bright),max(upper_dim,upper_bright)
    require(hi<lo and lo**4==sets['B439'][0][0] and hi**4==sets['B450'][-1][1],
            'B439 and B450 disjoint sharp limits')
    print(f'No shared gain: B439 needs >= {float(lo):.6f}, B450 <= {float(hi):.6f} (rounded).')


def analyze(pig):
    sys.path.insert(0,str(pig/'smooth'))
    import exact
    reports,days,vertices,original = facts(pig)
    data = dict(exact.eligible(pig))
    groups = defaultdict(list)
    for a in data:
        groups[days[a]].append(a)
    require(sorted(map(len,groups.values()))==[2,2,3,4],'date groups')
    output = [('reference','slope','pct','base_day','later_day','eyes','individual_fit',
               'max_at_one_gain','all_at_one_gain')]
    details = [('reference','animal','base_day','later_day','part','g_min','g_max')]
    settings = [('printed',s,int(p)) for s in exact.SLOPES for p in exact.PCTS]
    settings += [('printed','1',i) for i in range(11,20)] + [('first','1',10)]
    comparisons = 0
    for ref,s,pct in settings:
        sets = {}
        for a,y in data.items():
            values = y.copy()
            if ref=='first':
                for t,visit in enumerate(('base','later')):
                    tick = F(14*int(reports[a,visit]['division_uv']),1141)
                    for j in range(4):
                        n = vertices[a,visit,j+3]
                        require(n>2,'first-vertex resolution')
                        values['a',t,j] = tick*n
            v = sets[a] = gain_set(exact,values,int(2*F(s)),pct)
            if ref=='printed' and str(pct) in exact.PCTS:
                for g,cap in [('fixed',F(1)),('ten',F(11,10)),('free',None)]:
                    feasible = bool(v) if cap is None else any(l<=cap**4 and h>=1/cap**4 for l,h in v)
                    require(feasible==original[a,s,g,pct],('opposite projection',a,s,g,pct))
                    comparisons += 1
            if s=='1' and pct==10:
                if not v:
                    details.append((ref,a,*days[a],0,'',''))
                for part,(l,h) in enumerate(v,1):
                    details.append((ref,a,*days[a],part,f'{float(l)**.25:.9f}',f'{float(h)**.25:.9f}'))
        if (ref,s,pct)==('printed','1',10):
            proof(data,sets)
        for day,animals in sorted(groups.items()):
            spans = [sets[a] for a in animals]
            m,n = count(spans),len(spans)
            passing = sum(map(bool,spans))
            require(m<=passing<=n,'date maximum')
            output.append((ref,s,pct,*day,n,passing,m,int(m==n)))
    require(comparisons==660 and len(output)==121,'scenario count')
    return {'dates.csv':output,'gains.csv':details}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pig',type=Path,default=HERE.parent)
    cli.add_argument('--create',action='store_true',help='only if both output files are absent')
    args = cli.parse_args()
    require(count([[[1,2],[4,6]],[[3,3]],[[2,2]]])==2 and count([[],[]])==0,'gap and singleton')
    tables = analyze(args.pig)
    if args.create:
        require(not any((HERE/name).exists() for name in tables),'files already exist')
    for name,rows in tables.items():
        if args.create:
            with (HERE/name).open('x',encoding='ascii',newline='') as f:
                csv.writer(f,lineterminator='\n').writerows(rows)
        with (HERE/name).open(encoding='ascii',newline='') as f:
            require(list(csv.reader(f))==[list(map(str,r)) for r in rows],name)
    print('PASS 660 individual checks against input ranges and 120 date-pair summaries.')


if __name__=='__main__':
    main()
