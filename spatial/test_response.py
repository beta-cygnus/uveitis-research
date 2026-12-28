"""Independent checks using direct response amplitudes, exact fractions and feasible corners."""
from fractions import Fraction as F
from itertools import product
import math
import random
import unittest
import response as m


def direct(q, s, n):
    if s == 0:
        return q**n
    x=(s/(1-s))**(1/n)

    def amplitude(u):
        return u**n/(1+u**n)
    return amplitude(q*x)/amplitude(x)


class Tests(unittest.TestCase):
    def test_reference(self):
        self.assertAlmostEqual(m.optical_offset(.1,1),1.25)
        self.assertAlmostEqual(m.gain(1.25,.5,1)*.9,1.)
        self.assertIsNone(m.optical_offset(.1,1,.9))
        self.assertIsNone(m.optical_offset(.3,1,.7))
        self.assertIsNone(m.optical_offset(.05,1,.95))
        self.assertAlmostEqual(m.optical_offset(.3,1,.699999),300001.0)
        self.assertEqual(m.limits(.5,qhi=1,e=0,tau=1e-20)['force_loss'],2e-20)
        self.assertEqual(m.limits(1.0,qlo=.01,qhi=.01,s=0,n=10,e=0,tau=1)['force_loss'],1.0)
        self.assertTrue(m.limits(1e-6,qlo=1,qhi=1,e=0,r=.999999)['compatible'])
        self.assertAlmostEqual(m.limits(.25)['loss_max'],float(F(26,35)))
        self.assertAlmostEqual(m.limits(.5)['force_loss'],float(F(122,175)))
        self.assertIsNone(m.limits(.25)['force_loss'])
        self.assertEqual(m.limits(.25,c=.1)['loss_max'],1)

    def test_optimizations(self):
        for row in m.generate():
            w,loss,q,s,n,e,c=[row[k] for k in ('w','loss','qhi','s','n','e','c')]
            candidates=[((1-loss)*w + (1-w)*(1+z))*direct(illum,s,n)*(1+b)/(1+a)
                        for a,b,z,illum in product((-e,e),(-e,e),(-c,c),(1,q))]
            self.assertAlmostEqual(min(candidates),row['ratio_min'])
            self.assertAlmostEqual(max(candidates),row['ratio_max'])
            self.assertEqual(min(candidates)<=1+1e-10 and max(candidates)>=1-1e-10, bool(row['can_read_one']))
            self.assertEqual(loss<=row['max_loss_at_one']+1e-10, bool(row['can_read_one']))
            x=row['min_loss_forced_drop_20']
            self.assertEqual(x is not None and loss>=x-1e-10, max(candidates)<=.8+1e-10)
            g=row['q_offset_zero_error_stable_rest']
            if g is None:
                self.assertGreaterEqual(w*loss+s,1-1e-10)
            else:
                self.assertAlmostEqual(direct(g,s,n)*(1-w*loss),1)

    def test_arbitrary_intervals(self):
        gen=random.Random(13032)
        for _ in range(700):
            w=gen.uniform(.01,1)
            p=dict(s=gen.uniform(0,.999),n=gen.uniform(.5,2),c=gen.random(),
                   e=gen.uniform(0,.25),qlo=gen.uniform(.4,1),
                   qhi=gen.uniform(1,2),r=gen.uniform(0,2),tau=gen.uniform(.02,.8))
            z=m.limits(w,**p)
            def y(x,q,k,e):
                return direct(q,p["s"],p["n"])*(w*(1-x)+(1-w)*(1+k))*(1+e)/(1-e)
            for x in [i/30 for i in range(31)]:
                l=y(x,p['qlo'],-p['c'],-p['e'])
                h=y(x,p['qhi'], p['c'], p['e'])
                self.assertEqual(l<=p['r']<=h,z['compatible'] and z['loss_min']<=x<=z['loss_max'])
                self.assertEqual(h<=1-p['tau'], z['force_loss'] is not None and x>=z['force_loss'])

    def test_ceiling_and_zero(self):
        z=m.limits(1,qhi=1,e=0,r=0,tau=1)
        self.assertEqual((z['loss_min'],z['loss_max'],z['force_loss']),(1.,1.,1.))
        self.assertFalse(m.limits(.5,qhi=1,e=0,r=2)['compatible'])
        self.assertFalse(m.limits(.5,qhi=1,e=0,r=0)['compatible'])
        almost=m.limits(.999999999999,qhi=1,e=0,r=0,tau=1)
        self.assertFalse(almost['compatible'])
        self.assertIsNone(almost['force_loss'])
        self.assertEqual(m.limits(.25,c=1,r=0)['loss_min'],1)
        self.assertIsNone(m.optical_offset(1,1,0,1))
        self.assertEqual(m.ratio_range(1,1),(0.,0.))

    def test_area(self):
        self.assertEqual(m.share_band(.25,1),(.25,.25))
        for a in [0,.1,.3,1]:
            lo,hi=m.share_band(a,2)
            for x,y in product((1,1.25,2),repeat=2):
                v=a*x/(a*x+(1-a)*y)
                self.assertTrue(lo-1e-12<=v<=hi+1e-12)

    def test_bad_inputs(self):
        for key,val in (('w',0),('s',1),('e',.99),('r',-1),('n',0),('qlo',1.5),
                        ('tau',0),('c',math.inf),('w',True),('n',float('nan'))):
            with self.assertRaises(ValueError):
                m.limits(**{'w':.25,key:val})


if __name__ == '__main__':
    unittest.main()
