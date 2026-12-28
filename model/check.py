"""Independent checks of witnesses, sharp examples, dose budgets and constraints."""
import itertools as it
import csv
from collections import Counter
import unittest
from eyes import (BASE, MICE, READINGS, Setting, spectrum, one, record, options,
                  trace, rows, marks, edge, RULES, FORBID)


class Check(unittest.TestCase):
    def test_paths(self):
        self.assertEqual(READINGS,(1,2,3,4,7,8))
        self.assertEqual([marks(record(m)) for m in MICE],
                         [(11,),(2,),(11,),(7,9),(9,),(5,)])
        d = Counter((w[0]<x[0],w[1]>x[1]) for m in MICE
                    for x,w in zip(record(m),record(m)[1:]))
        self.assertEqual((d[True,True],d[True,False],d[False,True],d[False,False]),
                         (7,16,18,25))

    def test_others(self):
        other=BASE.parent/'proof'/'proof.csv'
        grid=rows(BASE/'grid.csv')
        self.assertEqual(len(grid),384)
        self.assertEqual(sum(int(r['feasible']) for r in grid),240)
        self.assertEqual(sorted(grid,key=str), sorted(rows(other),key=str))

    def test_local(self):
        focal=rows(BASE/'m4.csv')
        self.assertEqual(len(focal),72)
        actual=Counter()
        for x in focal:
            seq = [[int(x[n+str(t)+b]) for b in 'LR'] for n in 'vs' for t in (0,1)]
            self.assertEqual(list(map(sum,seq)),[6,1,3,4])
            self.assertTrue(all(x>y for x,y in zip(*seq[:2])))
            ds=list(map(lambda a,b:b-a, *seq[2:]))
            actual[max(ds)]+=1
            self.assertEqual(int(x['can_flat_both_cut2_cap1']),int(max(ds)==1))
        self.assertEqual(actual,{1:36,2:24,3:12})
        from focal import possibilities
        table=rows(BASE/'focal.csv')
        for r in table:
            if r['start']!='7' or r['s_cap']!='3' or r['exclude_offsets']!='0':
                continue
            # At week 8 both V<=1. With cut>=2 U_end is exactly zero.
            if int(r['cut'])<2:continue
            successes=0
            for a,b,c,d,e,f in possibilities(7,10,3):
                possible=[]
                for i in [0,1]:
                    h=range(int(r['cap'])+1 if a[i]>=int(r['cut']) else 1)
                    possible.append(any((c[i]+u,e[i]+v)==(d[i],f[i])
                                        for u,v in it.product(h,h)))
                successes+=all(possible)
            self.assertEqual(int(r['two_flat']),successes)

    def test_witnesses(self):
        index={r['name']:r for r in rows(BASE/'scenarios.csv')}
        groups=it.groupby(rows(BASE/'histories.csv'),key=lambda x:x['example'])
        n=0
        for name,rs in groups:
            q=index[name]
            r=list(rs)
            self.assertEqual(len(r),72)
            self.assertEqual(sum(int(x['s'+b])==3 for x in r if x['week']=='12' for b in 'LR'),6)
            self.assertEqual(sum(int(x['u'+b])>0 for x in r for b in 'LR'),int(q['changed']))
            count=0
            for m in MICE:
                series=[u for u in r if u['mouse']=='M'+str(m)]
                self.assertEqual([int(x['week']) for x in series],list(range(1,13)))
                for i,x in enumerate(series):
                    self.assertEqual(tuple(int(x[n+'L'])+int(x[n+'R']) for n in 'vs'),record(m)[i])
                    for b in 'LR':
                        v,s,u,t=[int(x[l+b]) for l in 'vsut']
                        self.assertTrue(0<=s<=3 and 0<=v<=4 and 0<=t<=4 and t==s+u)
                        if q['curve']:self.assertEqual(u,int(q['curve'][v]))
                        else:self.assertTrue(0<=u<=(int(q['cap']) if v>=int(q['cut']) else 0))
                    if not i:continue
                    y=series[i-1]
                    dif={l:[int(x[l+b])-int(y[l+b]) for b in 'LR'] for l in 'vsut'}
                    v,s,t,u=map(dif.get,['v','s','t','u'])
                    event=(sum(v)<0 and sum(s)>0 and t==[0,0] and min(s)>=0
                           and all(j==0 or k<0 for j,k in zip(s,v)))
                    self.assertEqual(int(x['strict_from_previous']),int(event))
                    count+=event
                    if q['case'] in ('bc','linked_bc','allflat'):
                        self.assertTrue(min(t)>=0 and v[0]*v[1]>=0 and s[0]*s[1]>=0)
                    if q['case'].startswith('linked'):
                        self.assertTrue(all(a==0 or a*b>0 for a,b in zip(u,v)))
            self.assertEqual(count,int(q['maximum']))
            n+=1
        self.assertGreaterEqual(n,10)

    def test_budget(self):
        for cut,expected in ((1,[0,1,2,3,4,5,5,6,6,7]),(2,[0,1,2,3,4,5,5,6,6,7]),
                             (3,[0,1,2,3,4,5,5,5,5,5]),(4,[0,1,2,3,4,4,4,4,4,4])):
            a=spectrum(Setting(1,cut))
            self.assertEqual([max(n for n,(c,h) in a.items() if c.changed<=x)
                              for x in range(10)],expected)
        for c in ('free','bc','allflat'):
            a=spectrum(Setting(1,2,c))[7][0]
            self.assertEqual((a.changed,a.new_falls,a.residual,a.offsets),
                             (9 if c=='free' else 12,0,0,0))

    def test_small_brute_force(self):
        for q in [Setting(1,1),Setting(1,2,'bc'),Setting(1,2,'linked'),
                  Setting(1,2,'free',rule='residual'),Setting(1,1,'c',rule='total_tie')]:
            z=((6,3),(1,4),(2,5))
            oracle={}
            for states in it.product(*(options(q,*p,i==2) for i,p in enumerate(z))):
                links=[edge(a,b) for a,b in zip(states,states[1:])]
                if any(fl & FORBID[q.case] for fl,_,_ in links):continue
                t=sum(v[RULES.index(q.rule)] for _,v,_ in links)
                cost=sum(v>0 for x in states for v in x[4:])
                oracle[t]=min(oracle.get(t,99999),cost)
            self.assertEqual(oracle,{n:c[0][0] for n,c in one(z,q).items()})

    def test_weak_common(self):
        r=rows(BASE/'scenarios.csv')
        g=[x for x in r if x['curve'] and x['feasible']=='1' and x['case']=='free']
        self.assertEqual(max(int(x['maximum']) for x in g if x['cap']=='1'),5)
        self.assertEqual(max(int(x['maximum']) for x in g),6)
        self.assertEqual(min(int(x['changed']) for x in g if x['maximum']=='6'),43)
        self.assertEqual(min(int(x['changed']) for x in g if x['cap']=='1' and x['maximum']=='5'),42)


if __name__=='__main__':
    unittest.main()
