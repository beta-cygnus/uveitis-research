"""Independent linkage audit. No animal assignments exported, no data downloads."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from itertools import permutations, product
from math import factorial, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def histogram(flags,groups):
    """Ryser inclusion-exclusion, encoding a count polynomial as one integer.

    Each permitted edge has weight radix for a flag and 1 otherwise. The
    permanent's coefficient of radix**j is the number of bijections with j
    flags. Each coefficient is at most n!, so there is no digit carry.
    """
    n = len(groups)
    radix = factorial(n)+1
    masks = []
    for i,row in enumerate(flags):
        ok = sum(1<<j for j in range(n) if groups[i]==groups[j])
        hits = sum(1<<j for j,value in enumerate(row) if value)
        masks.append((ok & hits,ok & ~hits))
    value = 0
    for subset in range(1,1<<n):
        # Inclusion-exclusion cancels choices omitting any column.
        term = 1
        for yes,no in masks:
            term *= (subset & yes).bit_count()*radix + (subset & no).bit_count()
            if not term:
                break
        value += -term if (n-subset.bit_count())%2 else term
    counts = Counter()
    for j in range(n+1):
        value,m = divmod(value,radix)
        if m:
            counts[j] = m
    require(not value and sum(counts.values())==prod(factorial(m) for m in Counter(groups).values()),
            'permanent total')
    return counts


def check_row(r,score,hist):
    fields = 'labelled minimum maximum possible_joins joins_matching_total'.split()
    computed = (score,min(hist),max(hist),sum(hist.values()),hist[score])
    require(tuple(int(r[k]) for k in fields)==computed,('summary',r['endpoint'],r['links']))


def pigs(folder):
    p = folder.parent/'pig'
    def series(file):
        return {(r['animal'],r['visit'],int(r['step'])):r for r in read(p/file)
                if r['eye']=='OD' and r['adapt']=='DA'}
    points = series('audit/markers.csv')
    raw = series('printed.csv')
    batch = {}
    for r in read(p/'reports.csv'):
        key,pair = r['animal'],r['path'].split('/')[0]
        require(batch.setdefault(key,pair)==pair, 'folder changes')
    require(len(raw)==len(points)==144 and sorted(Counter(batch.values()).values())==[4]*3,
            'profile roster')
    require(raw.keys()==points.keys(), 'unmatched markers')
    def resolved(k):
        m = points[k]
        return (F(raw[k]['a_ms'])<F(raw[k]['b_ms']) and
                int(m['ay'])-max(int(m['ny']),int(m['by']))>2)
    table = read(folder/'hidden.csv')
    checked = 0
    for first in (1,3):
        animals = [a for a in sorted(batch) if first==1 or
                   all(resolved(k) for k in raw if k[0]==a and k[2]>=first)]
        require(len(animals)==(12 if first==1 else 11), 'retained eyes')
        def ratio(a,b):
            return {j:F(raw[b,'later',j]['b_uv'])/F(raw[a,'base',j]['b_uv'])
                    for j in range(first,7)}
        ratios = [[ratio(a,b) for b in animals] for a in animals]
        def flag(d,endpoint):
            if endpoint.startswith('step'):
                return d[int(endpoint[4:])]<=F(4,5)
            low,high = min(d.values()), max(d.values())
            return {'any20':low<=F(4,5),'both20':low<=F(4,5) and high>=F(6,5),
                    'opposite':low<1<high}[endpoint]
        for endpoint in ('step'+str(first),'step6','any20','both20','opposite'):
            flags = [[flag(d,endpoint) for d in row] for row in ratios]
            labelled = sum(row[i] for i,row in enumerate(flags))
            for link in ('unrestricted','within_folder'):
                row, = [r for r in table if (int(r['first_step']),r['endpoint'],r['links'])
                        == (first,endpoint,link)]
                require(int(row['n'])==len(animals),'wrong denominator')
                groups = [batch[a] if link=='within_folder' else '*' for a in animals]
                check_row(row,labelled,histogram(flags,groups))
                checked += 1
    require(checked==len(table)==20, 'minipig summary count')
    print('20 whole-profile counts, attainable extremes and numbers of matching joins verified.')


def sourd(folder):
    data = {(r['animal'],r['eye']):r for r in read(folder.parents[2]/'adjacent'/'eyes.csv')}
    keys = tuple(product(('NHP1','NHP2'),'RL'))
    require(data.keys()==set(keys),'primate roster')
    # Keep ERG identities fixed. Only the whole paired OCT trajectory moves.
    oct_change = {k:int(v['w10'])-int(v['w0']) for k,v in data.items()}
    require([oct_change[k] for k in keys]==[28,-60,-17,15], 'thickness signs')
    table = read(folder/'sourd.csv')
    for wave in ('b','f'):
        def delta(k,a='',b=''):
            return F(data[k][wave+'10'+b])-F(data[k][wave+'0'+a])
        def selected(order):
            return {eye for eye,source in zip(keys,order) if delta(eye)*oct_change[source]<0}
        left,right = ({k for k in keys if k[1]==s} for s in 'LR')
        swapped = tuple(keys[i] for i in (1,0,3,2))
        require(selected(keys)==left and selected(swapped)==right,'OCT-key swap')
        keep_oct = {k for k,j in zip(keys,swapped) if oct_change[k]*delta(j)<0}
        require(keep_oct==left,'ERG-key swap')
        for order,expected in ((keys,{2}),(swapped,{2} if wave=='b' else {1,2})):
            options = [{delta(k,a,b)*oct_change[j]<0 for a,b in product('ab',repeat=2)}
                       for k,j in zip(keys,order)]
            require({sum(v) for v in product(*options)}==expected,'repeat sensitivity')
        for condition,pos in [('same_animal',0),('same_side',1),('unrestricted',None)]:
            hist = Counter(len(selected(p)) for p in permutations(keys)
                           if pos is None or all(i[pos]==j[pos] for i,j in zip(keys,p)))
            if condition=='same_side':
                require(hist=={0:1,2:2,4:1},'side-only result')
                if not any(r['links']==condition for r in table):
                    continue
            row, = [r for r in table if (r['endpoint'],r['links'])==(wave,condition)]
            check_row(row,len(left),hist)
    print('Sourd published summaries: left flags become right if OCT is swapped within animal.')
    print('ERG swap with OCT keys fixed: still left. Swapped OCT: flicker repeats allow 1 or 2.')


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--folder',type=Path,default=HERE)
    here = ap.parse_args().folder.resolve()
    pigs(here)
    sourd(here)
