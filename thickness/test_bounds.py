"""Checks with independent matching, sets of slots, and two extra dot reads."""
import itertools as it
import unittest
from random import Random
from bounds import (HERE,SERIES,ERG,read,positive,positions,changes,deficits,thickness,
                    frontier,snapshots,interval,transitions,min_positive,MEANS,bound,magnitude)


class Check(unittest.TestCase):
    def test_readings(self):
        cols=read(HERE.parent/'thickqa'/'dots.csv')
        other=read(HERE.parent/'errors'/'centres.csv')
        for tag,s in zip('ab',SERIES):
            for w in (8,10,12):
                ys=positions(s,w,3)
                y2=sorted(int(a['y_px']) for a in cols if a['bar']==f'{w}{tag}')
                self.assertEqual(len(ys),len(y2))
                self.assertLessEqual(max(abs(y-z) for y,z in zip(ys,y2)),1)
                q,=[a for a in other if a['week']==str(w) and a['wave']=='DA_b' and a['bar']==tag.upper()]
                dy=[abs(v-int(q[f'y{i}'])) for i,v in enumerate(positions(s,w,4),1)]
                self.assertLessEqual(max(dy),1)
                if w==12 and tag=='a':self.assertEqual(max(dy),0)
                self.assertLessEqual(abs(ERG[w][0]-float(q['zero'])),.5)
        self.assertEqual(sum(len(positions(s,w,3)) for s in SERIES for w in (8,10,12)),54)

    def test_observed(self):
        self.assertEqual([positive(s,12) for s in SERIES],[10,6])
        self.assertEqual([min_positive(MEANS[12,s][0]) for s in SERIES],[9,3])
        self.assertEqual([min_positive(MEANS[12,s][1]) for s in SERIES],[8,3])
        a=thickness(SERIES[0],12,2)
        f=deficits(SERIES[0],12,2)
        self.assertEqual([y for y,z in zip(positions(SERIES[0],12,3),a)
                          if magnitude(z)[1]<=5],[817,827,851,853,868])
        self.assertEqual([sum(lo>x for lo,hi in f) for x in (0,50,90,95)],[8,7,6,5])
        self.assertTrue(all(interval(12,y,0)[0]==interval(12,y,0)[1] for y in (817,827,868)))

    def test_unlinked_subsets(self):
        A=set(range(5))
        worlds=range(10)
        for d,flux in ((0,8),(50,7)):
            for h in (9,10):
                feasible=(len(A.intersection(f,g)) for f in it.combinations(worlds,flux)
                          for g in it.combinations(worlds,h))
                self.assertEqual(min(feasible),bound(5,flux,h))
        d=sorted(float(a) for a,_ in deficits(SERIES[0],12,2))
        for k in (3,4,5):
            self.assertEqual(min(max(n) for n in it.combinations(d,k)),d[k-1])

    def test_matching_by_brute_force(self):
        rng=Random(27)
        for rep in range(18):
            m=rng.randrange(3,7)
            # Endpoints and zero where contained suffice for min/max of a difference.
            a,b=[[(z,z+rng.randrange(4)) for z in [rng.randrange(-4,4) for _ in range(m)]]
                 for _ in range(2)]
            for kind in ('signed','closer','enter'):
                for h in (0,2):
                    tests=[]
                    for p in it.permutations(b):
                        ans=[]
                        for x,y in zip(a,p):
                            values=[]
                            for v,w in it.product(range(x[0],x[1]+1),range(y[0],y[1]+1)):
                                if kind=='signed':event=v>w+h
                                elif kind=='closer':event=abs(v)>abs(w)+h
                                else:event=abs(v)>h>=abs(w)
                                values.append(event)
                            ans.append((all(values),any(values)))
                        tests.append((sum(v[0] for v in ans),sum(v[1] for v in ans)))
                    self.assertEqual(changes(a,b,kind,h),(min(i for i,j in tests),max(j for i,j in tests)))

    def test_claims(self):
        s=[r for r in snapshots() if r['series']==SERIES[0] and r['week']==12 and r['band_um']==5]
        for d,a,b in ((0,[3,3,3,2,2,2],[2,2,2,1,1,1]),(50,[2,2,2,0,0,0],[1,1,1,0,0,0])):
            for name,y in (('min_plot_triple',a),('min_text_triple',b)):
                self.assertEqual([r[name] for r in s if r['deficit_over_uv']==d],y)
        s=next(r for r in s if r['deficit_over_uv']==0 and r['radius']==2)
        self.assertEqual((s['min_plot_and_low8'],s['min_text_and_low8']),(2,1))
        f=next(r for r in frontier() if r['radius']==2 and r['series']==SERIES[0]
               and r['week']==12 and r['k']==5)
        self.assertEqual((f['thickness_abs_at_most_um'],f['plot_positive_subset_uv'],
                          f['text_positive_subset_uv']),('4.810','92.673','51.485'))
        t=[r for r in transitions() if r['series']==SERIES[0] and r['start']==8 and
           r['end']==12 and r['radius']==2 and (r['margin_um']==0 or
           r['metric']=='enter' and r['margin_um']==5)]
        self.assertEqual([(r['metric'],r['min'],r['min_plot_and_low_end']) for r in t],
                         [('signed',3,1),('closer',2,0),('enter',1,0)])


if __name__=='__main__':unittest.main()
