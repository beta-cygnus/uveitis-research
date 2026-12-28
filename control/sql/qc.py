"""Independent SQL pivot from fixed IMPC records. No exports other than aggregate stdout."""
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction as F
from pathlib import Path
from statistics import median,mean
import json,math,sqlite3,sys


def pivot(root):
    files=sorted(root.glob('matched-*.json'))
    matches=json.loads((root/'matches.json').read_text())
    db=sqlite3.connect(':memory:')
    db.execute("""create table m(s text, oid text unique, animal text, sex text, genotype text,
       zyg text, specimen_group text,litter text,code text, version text, session text, visit text,
       age integer, strval text, val text, primary key(s,code))""")
    for f in files:
        response=json.loads(f.read_text())['response']
        assert response['start']==0 and len(response['docs'])==response['numFound']
        vals=[]
        for r in response['docs']:
            x=r.get('data_point')
            assert x is None or (x>0 and math.isfinite(x))
            vals.append((r['specimen_id'],r['observation_id'],r['external_sample_id'],r['sex'],
                         r.get('allele_accession_id',''),r['zygosity'],r['biological_sample_group'],
                         r['litter_id'],r['parameter_stable_id'],r['procedure_stable_id'],
                         r['experiment_id'],r['date_of_experiment'][:10],r['age_in_days'],r.get('category'),
                         str(x) if x is not None else None))
        db.executemany("insert into m values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",vals)
    assert db.execute("select count(*),count(distinct s),count(distinct animal),count(distinct session) from m").fetchone()==(5482,726,726,1440)
    for col in ('animal','sex','genotype','zyg','specimen_group','litter'):
        assert not db.execute(f"select s from m group by s having count(distinct {col})<>1").fetchall()
    for col in ('session','visit','age','version'):
        assert not db.execute(f"select s from m group by s,substr(version,1,4) having count(distinct {col})<>1").fetchall()
    assert not db.execute('select s from m group by session having count(distinct s)<>1').fetchall()
    db.row_factory=sqlite3.Row
    rows={r['s']:dict(r) for r in db.execute("""
     select s,animal,sex,genotype,zyg,specimen_group,litter,
      max(case when version like 'IMPC%' then version end) EYE,
      max(case when version like 'IMPC%' then visit end) exdate,
      max(case when version like 'IMPC%' then age end) exage,
      max(case when version='JAX_ERG_003' then visit end) ergdate,
      max(case when version='JAX_ERG_003' then age end) ergage,
      max(case when code='IMPC_EYE_017_001' then strval end) lens,
      max(case when code='IMPC_EYE_008_001' then strval end) cornea,
      max(case when code='IMPC_EYE_022_001' then strval end) tissue,
      max(case when code='IMPC_EYE_083_001' then strval end) vitreous,
      max(case when code='JAX_ERG_010_001' then val end) pR,
      max(case when code='JAX_ERG_012_001' then val end) pL,
      max(case when code='JAX_ERG_004_001' then val end) sR,
      max(case when code='JAX_ERG_007_001' then val end) sL
     from m group by s
    """)}
    use=set(sum(matches.values(),[]))
    assert len(matches)==269 and not use&matches.keys() and set(matches)|use==set(rows)
    for animal,r in rows.items():
        r['gap']=(date.fromisoformat(r['ergdate'])-date.fromisoformat(r['exdate'])).days if r['exdate'] else None
        assert r['gap'] is None or r['ergage']-r['exage']==r['gap']
        for comp in matches.get(animal,()):
            assert all(r[j]==rows[comp][j] for j in ('ergdate','sex'))
    return rows,matches


def grading(r):
    if not r['EYE']:return 'missing exam'
    if r['gap'] not in range(8):return 'timing'
    if r['vitreous']!='normal':return 'vitreous'
    if r['EYE']=='IMPC_EYE_001' and r['tissue']!='normal':return 'structure'
    if r['lens']==r['cornea']=='absent':return 'comparison'
    for field,other in [('lens','cornea'),('cornea','lens')]:
        if r[field] in ('present left eye','present right eye') and r[other]=='absent':
            return field
    return 'opacity'


def ratio(r,mode,side):
    pair=r[mode+'L'],r[mode+'R']
    if None in pair:return None
    a,b=map(F,pair)
    return a/b if side=='L' else b/a


def fmt(x):
    return f'{float(x):.5f}'


def stats(x):
    if not x:return '-'
    return ' '.join(map(str,(len(x),sum(v<1 for v in x),sum(v==1 for v in x),sum(v<=F(4,5) for v in x),fmt(median(x)))))


def records(rows,matches):
    for key,candidates in matches.items():
        r=rows[key]
        kind=grading(r)
        if kind not in ('lens','cornea'):continue
        side='L' if 'left' in r[kind] else 'R'
        for mode in ('p','s'):
            case=ratio(r,mode,side)
            if case is None:continue
            out=dict(id=key,field=kind,side=side,suffix=r['EYE'][-1],mode=mode,
                     case=case,date=r['ergdate'],sex=r['sex'],gap=r['gap'],control=None)
            for i,k in enumerate(candidates,1):
                comp=rows[k]
                ctrl=ratio(comp,mode,side)
                if grading(comp)!='comparison' or r['EYE']!=comp['EYE'] or ctrl is None:continue
                out.update(control=ctrl,control_id=k,choice=i,
                           same=(r['genotype'],r['zyg'])==(comp['genotype'],comp['zyg']),
                           known=bool(r['genotype'] and comp['genotype']),litter=(r['litter']==comp['litter']),
                           agegap=r['ergage']-comp['ergage'],equalgap=r['gap']==comp['gap'])
                break
            yield out


def groups(rows):
    out=defaultdict(list)
    for r in rows:out[(r['suffix'],r['field'],r['mode'])].append(r)
    return sorted(out.items())


def summary(rows,matches):
    print('QC flow')
    print(Counter((r['EYE'],grading(r),s in matches) for s,r in rows.items()))
    print('PRE-ERG',Counter((r['EYE'],grading(r),r['pR'] is None,r['sR'] is None or r['sL'] is None)
        for s,r in rows.items() if s in matches and grading(r) in ('lens','cornea')))
    print('N lower equal <=.8 median, then matched cases, control, same genotype, both sides')
    for group,rr in groups(records(rows,matches)):
        paired=[z for z in rr if z['control'] is not None]
        same=[z for z in paired if z['same']]
        known=[z for z in same if z['known']]
        print(' | '.join([str(group),stats([z['case'] for z in rr]),stats([z['case'] for z in paired]),
                          stats([z['control'] for z in paired]),'#ctrl '+str(len({z['control_id'] for z in paired})),
                          'same '+str((len(same),len(known))), 'expt'+str(len(set(z['date'] for z in rr)))]))
        print('same case/control',stats([z['case'] for z in same]),stats([z['control'] for z in same]))
        for side in 'LR':
            print(side,stats([z['case'] for z in rr if z['side']==side]),'paired',stats([z['case'] for z in paired if z['side']==side]),stats([z['control'] for z in paired if z['side']==side]))
        print('balanced',fmt(mean(mean(F(z['case']<1) for z in rr if z['side']==side) for side in 'LR')))
    print('dual comparisons both smaller, p only, s only, equal in one or other and neither')
    by_id={r['id']:{} for r in records(rows,matches)}
    for r in records(rows,matches):by_id[r['id']][r['mode']]=r
    print(Counter((v['p']['suffix'],v['p']['field'],v['p']['case']<1,v['s']['case']<1) for v in by_id.values() if len(v)==2))


if __name__=='__main__':
    summary(*pivot(Path(sys.argv[1])))
