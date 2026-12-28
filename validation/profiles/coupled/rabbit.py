"""A retrospective two-wave check of existing rabbit ERG peak measurements."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
X, Y = ('0.01','0.1','1'), ('0.03','0.3','3')
FIVE = ('0.1','0.3','1','3','10')
ALL = tuple(sorted(set(X+Y+FIVE), key=F))
FIELDS = ['rank','block','strength','R_N1_uV_x100','L_N1_uV_x100']
OUTCOMES = ('excluded','order','single','no_shared_q','no_shared_g','free_only','unit')
DETAIL = ('order_a','order_b','order_both','below','above','either_side')
N1_PIN = '9a955491334ee32663efcaa4911be976213022740431ed2ca9337a72f093569e'
EXTRA_PIN = '88f044f35d2e392da279b83ba4f7c9b686de5de98a4d27a434fd8ccd9561a234'


def check(condition, label):
    if not condition:
        raise ValueError(label)


def csv_text(rows):
    out = io.StringIO(newline='')
    csv.writer(out, lineterminator='\n').writerows(rows)
    return out.getvalue()


def keyed(rows):
    return {(int(r['rank']),int(r['block']),r['strength']): r for r in rows}


def verify_source(path, root, p_rows, prior):
    """Recover rank, episode, channel and both signed peak fields before appending 10."""
    sys.path.insert(0, str(root/'repeat'))
    import read
    check(read.table(read.extract(path)) == (root/'repeat/pairs.csv').read_text(encoding='utf8'),
          'Workbook and P1 projection disagree')
    ids, found = {}, {}
    p = keyed(p_rows)
    for r in read.rows(path):
        if r['stimName'] != 'SCOTOPIC' or int(r['epNum']) <= 8:
            continue
        who = r['subjectPIZ']
        episodes = ids.setdefault(who, {})
        b = episodes.setdefault(int(r['epNum']), len(episodes)+1)
        i = list(ids).index(who)+1
        level = F(r['flashStrength'])
        name = next(s for s in read.LEVELS if abs(level-F(s)) < F(1,10**12))
        side = {'OD':'R', 'OS':'L'}[r['eyeKey']]
        a, z = (100*F(r[k]) for k in ('PeakN1Ampl','PeakP1Ampl'))
        check(int(r['channel']) == int(side=='L') and abs(a-round(a)) < F(1,10**9)
              and abs(z-int(p[i,b,name][side+'_uV_x100'])) < F(1,10**9), 'Check channel or units')
        key = i,b,name,side
        check(key not in found, 'Duplicate source slot')
        found[key] = round(a)
    check(len(found) == 330, 'Unexpected source size')
    def project(levels):
        return csv_text([FIELDS] + [[i,b,s,found[i,b,s,'R'],found[i,b,s,'L']]
                        for i,b,s in product(range(1,6), range(1,4), levels)])
    check(project(ALL[:-1]) == prior, 'Earlier six N1 levels disagree with source')
    return project(('10',))


def wave_pairs(a, p, link):
    waves = {}
    for i,b,s in a:
        if link == 'stable' and i in (3,4):
            continue
        r = p[i,b,s]
        label = int(r['name_rank']) if link == 'name' else i
        for eye in 'RL':
            key = label,b,s,eye
            check(key not in waves, 'Overlapping assignment')
            waves[key] = (int(a[i,b,s][eye+'_N1_uV_x100']), int(r[eye+'_uV_x100']))
    return waves


def confirm(fit, s, waves, qs, e, oracle):
    # On the chosen across-block grids no ordering changes except at q=1.
    # Each representative q permits at most one interval per wave.
    failed, spaces = [], []
    for x,y in waves:
        failed.append(any(a*(1-e)>b*(1+e) for seq in (x,y)
                          for i,a in enumerate(seq) for b in seq[i+1:]))
        parts = [oracle.accepted(s,x,y,q,q,e) for q in qs]
        check(all(len(z) <= 1 for z in parts), 'Unexpected union at fixed q')
        spaces.append(parts)
    check(tuple(failed) == fit.order, 'Internal order mismatch')
    check(tuple(not f and not any(p) for f,p in zip(failed,spaces)) == fit.single,
          'Individual feasibility mismatch')
    joint = [(a[0],b[0]) for a,b in zip(*spaces) if a and b]
    spans = []
    for (low,hi),(other,cap) in joint:
        left = max(low,other)
        right = min((h for h in (hi,cap) if h is not None), default=None)
        if right is None or left <= right:
            spans.append((left,right))
    check(fit.separate == bool(joint) and fit.gains == oracle.merge(spans), 'Joint mismatch')
    check(fit.unit == oracle.contains(spans,1), 'Unit mismatch')
    return tuple(zip(*spaces))


def summarize(data, block, grids, pct, within, analyze, oracle, detail=None):
    first, second = grids
    s = tuple(map(F, first))
    if within:
        check(set(first).isdisjoint(second) and all(3*v == F(w) for v,w in zip(s,second)),
              'Expected disjoint nominal tripling')
        qs = (F(3),)
    else:
        check(first == second and all(b/a > 2 for a,b in zip(s,s[1:])), 'Check crossings')
        qs = F(1,2), F(1), F(2)
    e = F(pct,100)
    counts = {key:[] for key in OUTCOMES + DETAIL}
    animals = sorted({k[0] for k in data})
    for i,eye in product(animals, 'RL'):
        waves = [tuple(tuple(data[i,t,v,eye][wave] for v in grid)
                       for t,grid in zip((block, block if within else block+1), grids))
                 for wave in (0,1)]
        if min(peak for pair in waves for seq in pair for peak in seq) <= 0:
            counts['excluded'].append(i)
            continue
        fit = analyze(s, *waves[0], *waves[1], qs[0], qs[-1], e)
        branches = confirm(fit, s, waves, qs, e, oracle)
        if detail is not None and fit.status != 'order':
            for label, (a,b) in zip(('below','equal','above'),branches,strict=True):
                bounds = [value for span in (a,b) for value in (span[0] if span else ('',''))]
                detail.append([i,eye,fit.status,label]+bounds)
        counts[fit.status].append(i)
        if fit.status == 'order':
            counts[{(True,False):'order_a',(False,True):'order_b',(True,True):'order_both'}[fit.order]].append(i)
        elif fit.status == 'free_only':
            below = all(h is not None and h < 1 for _,h in fit.gains)
            above = all(l > 1 for l,_ in fit.gains)
            counts['below' if below else 'above' if above else 'either_side'].append(i)
    check(sum(len(counts[k]) for k in OUTCOMES)==2*len(animals), 'Eye partition')
    return [2*len(animals),len(animals)] + [
        n for ids in counts.values() for n in (len(ids),len(set(ids)))]


def table(prior, extra, p_rows):
    import independent as oracle
    from pair import analyze
    a_rows = [r for txt in (prior,extra) for r in csv.DictReader(txt.splitlines())]
    a,p = keyed(a_rows), keyed(p_rows)
    check(len(a_rows)==len(a)==105 and len(p_rows)==len(p)==165, 'Review projection sizes')
    check(set(a)==set(product(range(1,6),range(1,4),ALL)) <= set(p), 'Strength or identity mismatch')
    rows = [['contrast','link','blocks','levels_per_profile','error_pct','eyes','animals']+
            [c+'_'+unit for c in OUTCOMES+DETAIL for unit in ('eyes','animals')]]
    detail = [['rank','eye','status','q_vs_one','a_low','a_high','b_low','b_high']]
    for link in ('key','name','stable'):
        data = wave_pairs(a,p,link)
        for b,grid,pct in product((1,2), (FIVE,FIVE[:-1]), (10,5,20)):
            primary = link=='key' and b==1 and grid==FIVE and pct==10
            rows.append(['across',link,f'{b}-{b+1}',len(grid),pct] +
                        summarize(data,b,(grid,grid),pct,False,analyze,oracle,
                                  detail if primary else None))
    data = wave_pairs(a,p,'key')
    for b,start in product((1,2,3),(0,1)):
        rows.append(['nominal','key',b,3-start,10] +
                    summarize(data,b,(X[start:],Y[start:]),10,True,analyze,oracle))
    return csv_text(rows), csv_text(detail)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=HERE.parents[2])
    parser.add_argument('--source', type=Path, help='Optional original v1 workbook')
    args = parser.parse_args()
    sys.path.insert(0, str(args.root / 'validation/profiles'))
    import control
    p_rows = control.dataset()
    prior = (args.root/'validation/profiles/direction/n1.csv').read_text(encoding='utf8')
    extra = (HERE/'n1_10.csv').read_text(encoding='utf8')
    check(sha256(prior.encode()).hexdigest()==N1_PIN and sha256(extra.encode()).hexdigest()==EXTRA_PIN,
          'N1 projection changed')
    if args.source:
        check(verify_source(args.source, args.root, p_rows, prior)==extra, 'N1 at 10 disagrees')
        print('Workbook, both sides and seven retained N1 levels verified.')
    result, detail = table(prior,extra,p_rows)
    check((HERE/'rabbit.csv').read_text(encoding='utf8') == result, 'Changed comparison')
    check((HERE/'branches.csv').read_text(encoding='utf8') == detail, 'Changed gain limits')
    print('Verified 36 across-block and six within-block two-wave comparisons.')


if __name__ == '__main__':
    main()
