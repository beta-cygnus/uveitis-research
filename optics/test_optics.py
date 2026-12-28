from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import unittest

import optics as o


def witness(x,y,error,a):
    """At fixed 0<a<1, test all interval breakpoints for h=1/M directly."""
    ref = [((1-error)/d,(1+error)/d) for d in x]
    dim = [((1-error)/d,(1+error)/d) for d in y]
    u = sum(ref,())
    v = sum(dim,())
    candidates = {F(0),*u,*v}|{(j-a*k)/(1-a) for j in u for k in v}
    for h in candidates:
        if h<0:
            continue
        previous = max(v)
        for (lo,hi),(c,d) in zip(ref,dim):
            # Greedily use the largest possible inverse affected response.
            low = max(c,h,(lo-(1-a)*h)/a)
            previous = min(previous,d,(hi-(1-a)*h)/a)
            if previous<low:
                break
        else:
            return True
    return False


class Check(unittest.TestCase):
    def test_ratio(self):
        for q in (.1,.5,.9,1):
            for s in (0,.1,.5,.9):
                for n in (.7,1,1.3):
                    r = o.response(q,s,n)
                    self.assertAlmostEqual(q,o.inverse(r,s,n))
                    if s:
                        x = (s/(1-s))**(1/n)
                        h = lambda w:w**n/(1+w**n)
                        self.assertAlmostEqual(r,h(q*x)/h(x))
        self.assertGreater(o.demo(2),o.demo(4))

    def test_noise(self):
        self.assertAlmostEqual(o.required_loss(.8,.5,1,0)[0],1/3)
        self.assertEqual(o.required_loss(.8,.5,1,.12)[0],0)
        self.assertIsNone(o.required_loss(1.3,.4,1,.1))
        for err in (.05,.1,.2):
            lo,hi = o.required_loss(.4,.9,.7,err)
            k = (1+err)/(1-err)
            self.assertAlmostEqual(o.response(1-lo,.9,.7)/k,.4)
            self.assertAlmostEqual(o.response(1-hi,.9,.7)*k,.4)

    def test_exact_curve(self):
        x = (20,40,60,80)
        for a in (F(1,10),F(1,4),F(3,5),F(1)):
            y = tuple(100*a*z/(100-z+a*z) for z in x)
            self.assertEqual(o.profile(x,y,F(0)),(a,a))
        self.assertIsNone(o.profile((10,20),(12,18),0))
        # Identical saturated reference responses and distinct affected readings
        # are possible only as a mathematical limit a -> 0.
        self.assertEqual(o.profile((10,10),(5,7),0),(0,0))

    def test_projected_intervals(self):
        # Independent feasibility at fixed effective transmission powers.
        for x,y in o.PAIRS.values():
            for err in (F(0),F(1,20),F(1,10),F(1,5)):
                span = o.profile(x,y,err)
                candidates = [F(i,10) for i in range(1,10)]
                if span:
                    candidates.extend(k for k in span if 0<k<1)
                for a in candidates:
                    want = span is not None and span[0]<=a<=span[1]
                    self.assertEqual(witness(x,y,err,a),want)

    def test_seven(self):
        rows = list(o.profiles())
        self.assertTrue(all(r["ratio_only_error"] <= r["profile_error"]+1e-10 for r in rows))
        for pct,expected in [(5,2),(10,3),(20,6)]:
            self.assertEqual(sum(r["profile_error"]<=pct/100 for r in rows),expected)
        self.assertAlmostEqual(rows[1]["profile_error"],(158-126)/(158+126))
        self.assertAlmostEqual(rows[6]["profile_error"],(166-118)/(166+118))

    def test_cli(self):
        cmd = [sys.executable,"-B",str(Path(o.__file__)), "--ratio","0.8",
               "--saturation","0.5","--slope","1","--max-loss","0.1"]
        for err,answer in [("0.05",b"False"),("0.1",b"True")]:
            self.assertIn(answer,subprocess.check_output(cmd+["--error",err]))
        for value in ("NaN","inf","-0.1","1"):
            p = subprocess.run(cmd+["--error",value],capture_output=True)
            self.assertEqual(p.returncode,2)


if __name__=="__main__":
    unittest.main()
