"""Independent aggregate arithmetic or optional replay of the four JAX parameter tables."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from statistics import mean, median
import argparse
import json

# Per series: n, R lower, L lower, tied, dates, equal-date R-lower percent,
# median ratio. For Q, R/L scotopic is compared with R/L photopic.
EXPECTED = {
    'S': (4048, 2396, 1647, 5, 406, 58.765, 0.9356),
    'S-common': (4035, 2389, 1641, 5, 405, 58.911, 0.93552),
    'S-no-overlap': (2155, 1280, 873, 2, 242, 59.604, 0.93706),
    'S-earlier': (3709, 2216, 1490, 3, 296, 60.398, 0.92905),
    'S-2024': (135, 81, 54, 0, 42, 63.889, 0.93489),
    'S-recent': (204, 99, 103, 2, 68, 48.493, 1.00367),
    'P': (4578, 2215, 2362, 1, 417, 50.299, 1.01172),
    'P-common': (4035, 1950, 2084, 1, 405, 51.299, 1.01236),
    'P-no-overlap': (2467, 1224, 1242, 1, 252, 50.874, 1.00308),
    'P-earlier': (3709, 1772, 1936, 1, 296, 49.692, 1.01605),
    'P-2024': (285, 140, 145, 0, 44, 49.955, 1.00704),
    'P-recent': (584, 303, 281, 0, 77, 52.833, 0.9855),
    'Q': (4035, 2585, 1450, 0, 405, 61.202, 0.92423),
    'Q-common': (4035, 2585, 1450, 0, 405, 61.202, 0.92423),
    'Q-no-overlap': (2146, 1376, 770, 0, 242, 61.804, 0.92686),
    'Q-earlier': (3709, 2416, 1293, 0, 296, 64.722, 0.91747),
    'Q-2024': (125, 87, 38, 0, 41, 70.041, 0.91447),
    'Q-recent': (201, 82, 119, 0, 68, 40.555, 1.04),
    'S-first': (2294, 1391, 901, 2, 203, 61.583, 0.92682),
    'S-second': (1754, 1005, 746, 3, 203, 55.948, 0.94782),
    'S-control': (483, 268, 214, 1, 189, 53.801, 0.96396),
    'S-experimental': (3565, 2128, 1433, 4, 387, 59.195, 0.92996),
    'S-fresh-date': (2225, 1317, 905, 3, 251, 59.221, 0.9385),
    'S-fresh-litter': (3569, 2126, 1440, 3, 386, 59.147, 0.93241),
    'S-2019': (564, 374, 190, 0, 61, 66.037, 0.90931),
    'S-2020': (1531, 903, 627, 1, 129, 59.888, 0.94033),
    'S-2021': (1542, 884, 656, 2, 98, 56.844, 0.93757),
    'S-2022': (50, 38, 12, 0, 3, 74.423, 0.83188),
    'S-2023': (22, 17, 5, 0, 5, 66.0, 0.82938),
    'S-2025': (144, 71, 73, 0, 44, 50.17, 1.00625),
    'S-2026': (60, 28, 30, 2, 24, 45.417, 1.00112),
    'Q-unique-only': (4029, 2581, 1448, 0, 405, 61.219, 0.92426),
    'Q-recent-no-overlap': (114, 47, 67, 0, 41, 40.221, 1.02179),
    'Q-recent-control': (40, 18, 22, 0, 36, 44.444, 1.03982),
    'Q-recent-experimental': (161, 64, 97, 0, 61, 38.454, 1.04),
    'P-recent-complete': (201, 119, 82, 0, 68, 59.935, 0.93937),
    'P-recent-matched-dates-complete': (198, 116, 82, 0, 67, 59.337, 0.93984),
    'P-recent-incomplete': (383, 184, 199, 0, 76, 51.364, 1.0095),
    'P-recent-matched-dates-incomplete': (347, 170, 177, 0, 67, 53.201, 1.00696),
}


def require(ok):
    if not ok:
        raise ValueError('Input consistency or aggregate mismatch')


def load(source):
    def read(f):
        return json.loads((source/f).read_bytes(), parse_float=D)
    m=read('matches.json')
    excluded=set(m).union(*m.values())
    require(len(m)==269 and len(excluded)==726)
    fields=('date_of_experiment','experiment_id','litter_id','biological_sample_group',
            'external_sample_id','metadata_group','sex','age_in_days')
    keys={}
    v=defaultdict(dict)
    for i,n in [(4,4748),(7,4761),(10,5321),(12,5321)]:
        result=read(f'reserved-{i:03}.json')['response']
        require(result['start']==0 and result['numFound']==len(result['docs'])==n)
        for row in result['docs']:
            require(row['parameter_stable_id']==f'JAX_ERG_{i:03}_001' and
                    row['procedure_stable_id']=='JAX_ERG_003')
            k=row['specimen_id']
            meta=tuple(row[f] for f in fields)
            require(keys.setdefault(k,meta)==meta and i not in v[k])
            x=D(row['data_point'])
            require(x.is_finite() and x>0)
            v[k][i]=x
    pool={k for k in keys if 12 in v[k]}
    require(len(pool)==5321 and excluded<=pool)
    require(len({keys[k][1] for k in pool})==len(pool))
    dates={k:date.fromisoformat(keys[k][0][:10]) for k in pool}
    lit={k:str(keys[k][2]).strip() for k in pool}
    require(all(x=='None' or x.removeprefix('B-').isdigit() for x in lit.values()))
    group={k:keys[k][3] for k in pool}
    require(set(group.values())=={'experimental','control'})
    require(len({keys[k][5] for k in pool})==1)
    return pool-excluded,excluded,dates,lit,group,v


def summarize(x,values,dates):
    dirs=Counter()
    bydate=defaultdict(list)
    ratios=[]
    for k in x:
        a,b=values[k]
        dirs[(b>a)-(a>b)]+=1
        bydate[dates[k]].append(int(a<b))
        ratios.append(a/b)
    return (len(x),dirs[1],dirs[-1],dirs[0],len(bydate),
            round(100*mean(mean(a) for a in bydate.values()),3),round(float(median(ratios)),5))


def replay(source):
    held,excluded,dates,lit,group,v=load(source)
    s={k:(v[k][4],v[k][7]) for k in held if {4,7}<=v[k].keys()}
    p={k:(v[k][10],v[k][12]) for k in held if 10 in v[k]}
    both=s.keys()&p.keys()
    q={k:(s[k][0]*p[k][1],s[k][1]*p[k][0]) for k in both}
    d0={dates[k] for k in excluded}
    l0={lit[k] for k in excluded}|{'None',''}
    clean={k for k in held if dates[k] not in d0 and lit[k] not in l0}
    early=set(sorted({dates[k] for k in s})[:203])
    late={k for k in held if dates[k].year>=2025}
    before={k for k in held if dates[k].year<2024}
    native={k:(*s[k],*p[k]) for k in both}
    repeats=Counter(native.values())
    unique={k for k in both if repeats[native[k]]==1}
    res={}
    def save(label,selection,values):
        res[label]=summarize(selection & values.keys(),values,dates)
    for code,val in [('S',s),('P',p),('Q',q)]:
        save(code,held,val)
        save(code+'-common',both,val)
        save(code+'-no-overlap',clean,val)
        for lab,subset in [('earlier',before),('2024',held-before-late),('recent',late)]:
            save(code+'-'+lab,subset,val)
    for code,subset in [('first',{k for k in s if dates[k] in early}),
                        ('second',{k for k in s if dates[k] not in early}),
                        ('control',{k for k in held if group[k]=='control'}),
                        ('experimental',{k for k in held if group[k]=='experimental'}),
                        ('fresh-date',{k for k in held if dates[k] not in d0}),
                        ('fresh-litter',{k for k in held if lit[k] not in l0})]:
        save('S-'+code,subset,s)
    for x in range(2019,2027):
        save('S-'+str(x),{k for k in held if dates[k].year==x},s)
    save('Q-unique-only',unique,q)
    save('Q-recent-no-overlap',clean&late,q)
    for gp in ('control','experimental'):
        save('Q-recent-'+gp,{k for k in late if group[k]==gp},q)
    complete=late&both
    incomplete=(late&p.keys())-both
    common_dates={dates[k] for k in complete}&{dates[k] for k in incomplete}
    for code,z in [('complete',complete),('incomplete',incomplete)]:
        save('P-recent-'+code,z,p)
        save('P-recent-matched-dates-'+code,{k for k in z if dates[k] in common_dates},p)
    def stress(keys):
        def n(h):
            return sum((s[k][0]+h)*(p[k][1]+h)<(s[k][1]-h)*(p[k][0]-h) for k in keys)
        return n(D('0.05')),n(D('-0.05'))
    def large(values,subset):
        return tuple(sum(5*values[k][i]<=4*values[k][1-i] for k in subset) for i in (0,1))
    def sign(pair):
        r,l=pair
        return (l>r)-(r>l)
    # Frozen supplementary checks of the pair arithmetic.
    require([len(held),len(before),len(late),len(d0),len(l0-{'None',''})]==[4595,3709,588,165,426])
    require({k for k in held if lit[k].isdigit()}==before)
    require(sum(lit[k]=='None' for k in held)==161 and len(held-before)==886)
    require(max(early)==date(2021,2,3))
    require(stress(both)==(2566,2601) and stress(complete)==(81,83))
    require(large(s,both)==(1156,608) and large(p,both)==(851,933))
    require(Counter(repeats.values())=={1:4029,2:3})
    crossings=Counter((sign(s[k]),sign(p[k])) for k in both)
    require(crossings=={(1,1):1558,(1,-1):830,(-1,1):390,(-1,-1):1251,
                        (1,0):1,(0,1):2,(0,-1):3})
    return res


def checks(t):
    for k,(n,r,l,ties,days,balanced,ratio) in t.items():
        require(n==r+l+ties and min(r,l,ties)>=0 and 0<days<=n and 0<=balanced<=100 and ratio>0)
    def split(label,*names,bydate=True):
        for j in range(5 if bydate else 4):
            require(t[label][j]==sum(t[z][j] for z in names))
    split('S','S-first','S-second')
    split('S','S-control','S-experimental',bydate=False)
    split('S',*[f'S-{y}' for y in range(2019,2027)])
    for k in 'SPQ':
        split(k,*[k+'-'+a for a in ('earlier','2024','recent')])
    split('P-recent','P-recent-complete','P-recent-incomplete',bydate=False)
    split('Q-recent','Q-recent-experimental','Q-recent-control',bydate=False)
    require(t['Q']==t['Q-common'] and t['S-common'][0]==t['P-common'][0]==t['Q'][0])
    for label,base in [('S',4595),('Q',4595),('S-recent',588),('Q-recent',588)]:
        n,r=t[label][:2]
        print(label,'R lower (Q below 1) count range allowing either outcome if missing:',r,r+base-n,'of',base)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,help='Local reference snapshot, no network access')
    args=parser.parse_args()
    if args.source:
        require(replay(args.source)==EXPECTED)
        print('Four parameter tables and the exclusion roster match the frozen aggregates.')
    checks(EXPECTED)
    for group in ('S','P','S-common','P-common','Q','S-no-overlap','Q-recent'):
        print(group,*EXPECTED[group])


if __name__=='__main__':
    main()
