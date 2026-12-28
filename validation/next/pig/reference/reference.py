"""Post hoc displayed-origin sensitivity for right-eye DA steps 3 to 6."""
import argparse
import csv
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
KINDS = ('printed', 'display_N', 'display_first', 'shift_printed')
GAINS = ('fixed', 'common', 'separate')


def insist(ok, reason):
    if not ok:
        raise ValueError(reason)


def index(path):
    result = {}
    with path.open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):
            if (r['eye'],r['adapt']) == ('OD','DA'):
                key = (r['animal'],r['visit'],int(r.get('step',0)))
                insist(key not in result, 'duplicate source row')
                result[key] = r
    return result


def alternatives(animal, original, markers, reports):
    for kind in KINDS:
        values = []
        for i,v in enumerate(('base','later')):
            visit = []
            tick = F(14*int(reports[animal,v,0]['division_uv']),1141)
            for j,h in enumerate(original[i],3):
                m = markers[animal,v,j]
                n,a = int(m['ny']),int(m['ay'])
                insist(a-n>2 and a>2, 'reference separation not resolved')
                options = (h, (a-n)*tick, a*tick, h+n*tick)
                insist(min(options)>0, 'positive magnitude required')
                visit.append(options[KINDS.index(kind)])
            values.append(visit)
        yield kind,values


def witness(a,b):
    """Direct 10% check for a particular q=2, g=1.3. All eight x are distinct.

    At q=2 each later reading lies after its own earlier reading and before
    the next earlier one. Enforce the least prefix majorant on a and the
    lesser of prefix and suffix maxima on b, after rescaling each later value.
    """
    for wave, (x,y) in enumerate((a,b)):
        z = [v for pair in zip(x,[t*F(10,13) for t in y]) for v in pair]
        for i,h in enumerate(z):
            bound = max(z[:i+1])
            if wave:
                bound = min(bound,max(z[i:]))
            if 9*bound>11*h:
                return False
    return True


def run(pig):
    sys.path.insert(0,str(pig.resolve()))
    from joint_check import GRID, mode, profiles, pct_min, fits

    markers = index(pig/'audit'/'markers.csv')
    reports = index(pig/'reports.csv')
    counts = Counter()
    rejected = {kind:set() for kind in KINDS}
    rows = []
    for animal,(original,b) in profiles(pig):
        for kind,a in alternatives(animal,original,markers,reports):
            tests = [mode((a,b),q) for q in GRID]
            best = {g:min(t[g] for t in tests) for g in GAINS}
            for g in GAINS:
                counts[kind,g] += int(fits(best[g],10))
            if not fits(best['common'],10):
                rejected[kind].add(animal)
            if animal=='B426':
                insist(witness(a,b)==(kind in KINDS[2:]), 'B426 witness')
            rows.append((animal,kind,*(f'{pct_min(best[g]):.6f}' for g in GAINS)))
    insist(len(rows)==44,'paired roster')
    for kind in KINDS:
        expected = {'B435','B426'} if kind in KINDS[:2] else {'B435'}
        insist(rejected[kind]==expected,'common-gain crossing')
        insist([counts[kind,g] for g in GAINS]==[5,11-len(expected),11], 'counts')
        print(kind, 'fixed / common / separate at 10% out of 11:',
              *(counts[kind,g] for g in GAINS))
    return [('animal','variant',*(g+'_pct' for g in GAINS)),*rows]


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pig',type=Path,default=HERE.parent)
    p.add_argument('--create',action='store_true',help='only if sensitivity.csv is absent')
    args = p.parse_args()
    values = run(args.pig)
    file = HERE/'sensitivity.csv'
    if args.create:
        with file.open('x',encoding='ascii',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(values)
    with file.open(encoding='ascii',newline='') as f:
        insist([tuple(r) for r in csv.reader(f)]==values,'sensitivity.csv differs')
    print('Matched 44 rows, 132 minima and the explicit B426 example.')
