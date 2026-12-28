"""Check published-plot calculations without the analysis or extraction modules."""
from collections import Counter,defaultdict
import csv
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE/name).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


# Hand-checked Table S2 sets. A and B are published post hoc outcome groups.
A = {7,8,9,10,11}
B = {3,5,6,12,13}
BLUR = {11,3,12}
ATROPHY = {9,3,5,12,13}
MARKED = {9,11,3,5,12,13}
CHANNELS = ('DA0.01','DA10','LA5','LA5_30Hz')
MARKS = {(m['row'],m['channel'],m['role']):m for m in read('marks.csv')}


def intervals(row,ch,role,r):
    m = MARKS[row,ch,role]
    # Coordinates doubled for exact half-pixel arithmetic.
    v = [int(F(m[k])*2) for k in ('start_y','peak_y','tick_top','tick_bottom')]
    vals = []
    for offsets in product((-2*r,2*r),repeat=4):
        a,b,c,d = (x+y for x,y in zip(v,offsets))
        vals.append(F(a-b,d-c))
    return min(vals),max(vals)


@lru_cache(None)
def corners(row,ch,r):
    a = intervals(row,ch,'index',r)
    b = intervals(row,ch,'fellow',r)
    candidates = [x/y for x,y in product(a,b)]
    return min(candidates),max(candidates)


class Audit(unittest.TestCase):
    def test_cases(self):
        cases = {int(r['case_id']):r for r in read('eyes.csv')}
        self.assertEqual(set(cases),A|B)
        for key,val,expected in (('group','A',A),('group','B',B),('index_side','L',{8}),
                                 ('other_operated','1',{8}),('blur_d5','1',BLUR),
                                 ('clear_since_day','14',BLUR),('clear_since_day','5',(A|B)-BLUR),
                                 ('atrophy_d28','1',ATROPHY),('onl_d28','marked',MARKED),
                                 ('leak_d28','1',{3,5,6}),('fig3_key','B5',{12}),
                                 ('lens_opacity_mentioned','yes',{12})):
            self.assertEqual({k for k,v in cases.items() if v[key]==val},expected)
        self.assertEqual([k for k,v in cases.items() if v['fig3_key']],[12])
        self.assertEqual(BLUR & ATROPHY,{3,12})
        self.assertEqual(BLUR - MARKED,set())

    def test_excursions(self):
        self.assertEqual(len(MARKS),80)
        rows = read('readings.csv')
        self.assertEqual(len(rows),40)
        for rec in rows:
            row,ch = rec['row'],rec['channel']
            self.assertAlmostEqual(float(corners(row,ch,0)[0]),float(rec['normalized']),delta=0.00000051)
            for r in (1,2,4):
                for key,b in zip(('lo','hi'),corners(row,ch,r)):
                    self.assertAlmostEqual(float(b),float(rec[key+str(r)]),delta=0.00000051)
        for ch,(a,b) in zip(CHANNELS,((21,61.5),(61,110),(53,105),(40.5,90))):
            for role,value in [('index',a),('fellow',b)]:
                m = MARKS['B5',ch,role]
                self.assertEqual(F(m['start_y'])-F(m['peak_y']),value)
            self.assertLess(corners('B5',ch,4)[1], F(4,5))

    def test_separate_jpeg(self):
        rows = read('web.csv')
        self.assertEqual(len(rows),32)
        pairs = defaultdict(dict)
        for r in rows:
            pairs[r['channel'],r['threshold']][r['role']] = F(r['start_y'])-F(r['peak_y'])
        self.assertEqual(len(pairs),16)
        for (ch,_),v in pairs.items():
            self.assertLess(abs(v['index']/v['fellow']-corners('B5',ch,0)[0]), F(3,100))

    def test_common_factor(self):
        self.assertGreater(corners('B5','DA10',2)[0],corners('B5','DA0.01',2)[1])
        for ch in CHANNELS:
            low,high = corners('B5',ch,3)
            self.assertLessEqual(low,F(48,100))
            self.assertLessEqual(F(48,100),high)

    def test_key_free(self):
        certain = {j for j in range(1,6) if corners('B'+str(j),'DA0.01',4)[1] < F(4,5)}
        self.assertEqual(certain,{4,5})
        self.assertEqual(len(certain)+len(ATROPHY&B)-len(B),1)

    def test_all_assignments_by_cardinality(self):
        published = read('limits.csv')
        self.assertEqual(len(published),120)
        self.assertEqual(Counter(r['scenario'] for r in published),
                         Counter(text_link=30,text_link_omit8=30,text_link_omit8_12=30,no_key_omit8=30))
        for r in published:
            linked = r['scenario'].startswith('text_link')
            retained = (A|B)-({'text_link':set(),'text_link_omit8':{8},'text_link_omit8_12':{8,12},
                              'no_key_omit8':{8}}[r['scenario']])
            self.assertEqual(int(r['n']),len(retained))
            self.assertEqual(int(r['assignments']),2880 if linked else 14400)
            use = CHANNELS if r['channel']=='all4' else [r['channel']]
            for key,subset in (('low',retained),('atrophy_low',retained&ATROPHY),
                               ('blur_atrophy_low',retained&ATROPHY&BLUR)):
                for order,idx in [('min',1),('max',0)]:
                    count = 0
                    for group,ids in (('A',A),('B',B)):
                        marked = {i for i in range(1,6)
                                  if all(corners(group+str(i),ch,int(r['radius']))[idx]<F(r['limit']) for ch in use)}
                        free = set(ids)
                        if group=='B' and linked:
                            count += int(12 in subset and 5 in marked)
                            marked.discard(5)
                            free.remove(12)
                        j,k,n = len(subset&free),len(marked),len(free)
                        count += max(0,j+k-n) if order=='min' else min(j,k)
                    self.assertEqual(count,int(r[key+'_'+order]))


if __name__=='__main__':
    unittest.main()
