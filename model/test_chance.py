"""Finite-law, short-exhaustive and direct sampling checks."""
from collections import Counter
from itertools import combinations,product
from random import Random
import math
import unittest
from chance import STYLES,scenario,law,profile,convolve
from placement import (table,placements,selections,eligible,POLICIES)
from eyes import MICE,record,observed,marks,rows,BASE
from simulate import backwards
from bisect import bisect_right


def draw(z,policy):
    objs=[]
    for x in product(*(observed(*p,t==len(z)-1) for t,p in enumerate(z))):
        slots=[]
        for i,(v,w,s,r) in enumerate(x):
            for j,eye in enumerate((v,w)):
                next_v=x[i+1][j] if i+1<len(z) else 5
                if policy=='any' or (eye>=2 and (policy=='high' or
                    (policy=='fall' and next_v<eye) or (policy=='cross' and next_v<2))):
                    slots.append((i,j))
        for k in range(min(len(slots),3)+1):
            for pick in combinations(slots,k):
                n=0
                for t in marks(z):
                    a,b=x[t-1],x[t]
                    if all(b[j+2]>=a[j+2] and
                           (b[j+2]==a[j+2] or a[j]>b[j]) and
                           a[j+2]+((t-1,j) in pick)==b[j+2]+((t,j) in pick) for j in (0,1)):
                        n+=1
                objs.append((len(slots),k,n))
    return Counter(objs)


def sample_fixed(n=10000):
    rng=Random(71832)
    maps={m:backwards(record(m),'together') for m in MICE}
    target=[(m,w) for m in MICE for w in marks(record(m))]
    outcomes={p:[] for p in POLICIES}
    for _ in range(n):
        seq={}
        cand={p:[] for p in POLICIES}
        for m in MICE:
            x=None
            for i,tab in enumerate(maps[m]):
                choices,c=tab[x]
                x=choices[bisect_right(c,rng.randrange(c[-1]))]
                t=12-i
                seq[m,t]=x
                for b in (0,1):
                    a=(m,t,b)
                    cand['any'].append(a)
                    if x[b]<2:continue
                    cand['high'].append(a)
                    if t==12 or seq[m,t+1][b]>=x[b]:continue
                    cand['fall'].append(a)
                    if seq[m,t+1][b]<2:cand['cross'].append(a)
        for p,c in cand.items():
            if len(c)<9:continue
            sel=set(rng.sample(c,9))
            count=0
            for m,t in target:
                a=seq[m,t]
                b=seq[m,t+1]
                if all(b[j+2]>=a[j+2] and (b[j+2]==a[j+2] or a[j]>b[j]) and
                       a[j+2]+((m,t,j) in sel)==b[j+2]+((m,t+1,j) in sel) for j in (0,1)):
                    count+=1
            outcomes[p].append(count)
    return outcomes


class Check(unittest.TestCase):
    def test_marginals(self):
        for p,r in product((0,.1,.5,.95,1),(0,.8,1)):
            a,b,c,d=law(p,r)
            self.assertAlmostEqual(a+b+c+d,1)
            self.assertAlmostEqual(b+d,p)
            self.assertAlmostEqual(c+d,p)
            self.assertAlmostEqual(d-p*p,r*p*(1-p))

    def test_identity(self):
        for style,p,rho,alpha in product(STYLES,(0.,.1,.25,.5,1.),(0,.8),(0,.8)):
            ans,d,t=scenario(style,2,p,rho,alpha)
            self.assertAlmostEqual(sum(d),1)
            self.assertAlmostEqual(sum(t.values()),ans['expected'])
            self.assertLessEqual(ans['expected'],ans['favorable_mean']+1e-9)
            if style!='uniform':
                self.assertAlmostEqual(t['M4w7'],p*(1-p)*(1-rho))
            if p==1:self.assertAlmostEqual(ans['favorable_mean'],5)
            if p==0:self.assertAlmostEqual(ans['expected'],0)

    def test_local_exhaustive(self):
        for policy in POLICIES:
            for z in [((6,3),(1,4)),((7,4),(5,5),(6,5),(1,6))]:
                dist=placements(z,'uniform',policy)
                obs=Counter()
                for (d,pat),w in dist.items():
                    for key,x in selections(d,pat,3).items():
                        obs[key]+=w*x
                self.assertEqual(obs,draw(z,policy))

    def test_fixed(self):
        for p in POLICIES:
            ref=table('together',p)
            for r in ref:
                self.assertAlmostEqual(sum(r[f'prob_{i}'] for i in range(8)),1)
                if r['misses']<9 or p=='cross':self.assertEqual(r['prob_7'],0)
                if r['misses']==0:self.assertEqual(r['mean'],0)
            if p=='any':self.assertEqual(ref[9]['eligible_mean'],144)
            if p=='high':
                self.assertAlmostEqual(ref[9]['eligible_mean'],scenario(p=1.)[0]['missed'])

    def test_random_budget(self):
        for p,out in sample_fixed().items():
            k=len(out)
            est=sum(out)/k
            se=math.sqrt(sum((v-est)**2 for v in out)/(k*(k-1)))
            ex=table('together',p)[9]
            self.assertLess(abs(est-ex['mean']),5*se+.001)
            self.assertLess(abs(k/10000-ex['valid_weight']),.002)
            print(p,k,f'{est:.5f}',f'{se:.5f}',f"{ex['mean']:.5f}")

    def test_sources(self):
        self.assertEqual(len(rows(BASE/'chance.csv')),1344)
        self.assertEqual(len(rows(BASE/'placement.csv')),208)
        self.assertEqual(len(rows(BASE/'mc.csv')),72)


if __name__=='__main__':unittest.main()
