"""Stress test control replacement, directional skew and omitted dates. Descriptive only."""
from qc import *


def pct(x):return round(float(x)*100,2)


def diff(v,f):
    if not v:return None
    return F(sum(int(f(r['case']))-int(f(r['control'])) for r in v),len(v))


def side_balanced(v,f):
    x=[diff([q for q in v if q['side']==s],f) for s in 'LR']
    return None if None in x else sum(x)/2


def challenge(rows,matches):
    for k,rr in groups(records(rows,matches)):
        if k[0]!='1':continue
        paired=[r for r in rr if r['control'] is not None]
        date_groups=set(r['date'] for r in paired)
        ns=Counter(q['control_id'] for q in paired)
        nr=[q for q in paired if ns[q['control_id']]==1]
        unique=list({q['control_id']:q for q in paired}.values())
        same=[q for q in paired if q['same']]
        strict=[q for q in same if q['known']]
        print('GROUP',k,'pairs,unique/no_reuse/same/strict',len(paired),len(unique),len(nr),len(same),len(strict))
        print('matches use #1',sum(q['choice']==1 for q in paired),'same litter',sum(q['litter'] for q in paired),
              'examdate',sum(q['equalgap'] for q in paired),'age',sum(q['agegap']==0 for q in paired))
        for name,group,key in [('all',rr,'id'),('paired',paired,'id'),('unique',unique,'control_id')]:
            cases=[rows[z[key]] for z in group]
            print(name,'raw Right/Left',stats([ratio(z,k[2],'R') for z in cases]),'by year',
                  [(y,len(list(a)),sum(ratio(v,k[2],'R')<1 for v in a)) for y,a in sorted(byyear(cases).items())])
        print('Paired ratio of ratios',stats([q['case']/q['control'] for q in paired]),'paired median difference',
              fmt(median([q['case']-q['control'] for q in paired])))
        for line,f in [('lt',lambda x:x<1),('low',lambda x:x<=F(4,5))]:
            by_date=[diff([r for r in paired if r['date']!=d],f) for d in date_groups]
            dD=[q for q in paired if q['litter'] and q['same']]
            compared=dict(all=paired,dropReuse=nr,same=same,strict=strict,litter=dD)
            print(line,'case,ctrl n',[(l,len(yy),sum(f(q['case']) for q in yy),sum(f(q['control']) for q in yy)) for l,yy in compared.items()])
            print(line,'balanced',pct(side_balanced(paired,f)), 'drop_date',pct(min(by_date)),pct(max(by_date)))
            # Select any eligible candidate in the pre-ranked pairs only.
            low=hi=either=0
            for q in paired:
                compare=[rows[u] for u in matches[q['id']] if rows[u]['EYE']=='IMPC_EYE_001' and grading(rows[u])=='comparison' and ratio(rows[u],k[2],'R') is not None]
                effects=[int(f(q['case']))-int(f(ratio(rec,k[2],q['side']))) for rec in compare]
                low+=min(effects);hi+=max(effects);either+=len(effects)>1
            print(line,'alternative min/max',low,hi,'dual supports',either)
    for eye in ['IMPC_EYE_001','IMPC_EYE_003']:
        for mode in ['p','s']:
            ctrl=[z for key,z in rows.items() if key not in matches and grading(z)=='comparison' and z['EYE']==eye and ratio(z,mode,'R') is not None]
            print('All controls R/L',eye[-1],mode,stats([ratio(r,mode,'R') for r in ctrl]))
            d=defaultdict(list)
            for r in ctrl:d[r['ergdate']].append(ratio(r,mode,'R'))
            print('#dates',len(d),'directions by date and extreme precision',sum(median(x)<1 for x in d.values()),fmt(median(median(x) for x in d.values())))


def byyear(cases):
    all=defaultdict(list)
    for a in cases:all[a['ergdate'][:4]].append(a)
    return all


if __name__=='__main__': challenge(*pivot(Path(sys.argv[1])))
