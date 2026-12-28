"""Arithmetic lower bounds and direct witness checks independent of state pruning."""
from itertools import product
import sys
import unittest
import joint as j

parser = j.ArgumentParser(description=__doc__)
parser.add_argument("--base",type=j.Path,default=j.HERE.parent)
args,extra = parser.parse_known_args()
series = j.data(args.base)


class JointTests(unittest.TestCase):
    def certify(self, paths, hist, flat):
        # Check a whole supplied history without using transition or cost code.
        changes = cells = threes = 0
        failures, events = set(), set()
        for m,track in paths.items():
            self.assertEqual(len(hist[m]),12)
            for w,(row,v) in enumerate(zip(track,hist[m]),1):
                self.assertEqual(tuple(v[i]+v[i+1] for i in (0,2,4)),row)
                self.assertTrue(all(0<=n<=4 for n in v))
                self.assertTrue(max(v[2:4])<=3)
                threes += (w==12)*v[2:4].count(3)
                for i in (0,1):
                    u = [v[k+4]-v[k] for k in (2+i,4+i)]
                    self.assertTrue(all(0<=n<=int(v[i]>=2) for n in u))
                    changes += bool(max(u))
                    cells += sum(u)
                if w==1:
                    continue
                a = track[w-2]
                if a[0]<=row[0]:
                    continue
                x = hist[m][w-2]
                before,after = x[6:],v[6:]
                nonrise = all(a>=b for a,b in zip(before,after))
                if row[1]<=a[1] and row[2]<=a[2]:
                    self.assertTrue(nonrise)
                    continue
                events.add((m,w-1))
                aligned = all(v[k]<=x[k] or v[k%2]<x[k%2] for k in range(2,6))
                stable = before==after and all(v[k]>=x[k] for k in range(2,6))
                if not aligned or not (stable if flat else nonrise):
                    failures.add((m,w-1))
        self.assertEqual(threes,6)
        self.assertEqual(failures,{(6,7),(6,5)} if flat else {(6,7)})
        return len(events),len(events-failures),changes,cells,cells

    def test_all_readings(self):
        n = 0
        for s,r in product(range(1,9),range(1,17)):
            p = series(s,r)
            if s in (5,6):
                self.assertFalse(j.admissible(p))
                continue
            n += 1
            self.assertEqual(p[6][6:8],((3,2,3),(2,2,5)))
            self.assertEqual(p[2][5:8],((6,4,6),(5,3,6),(4,3,7)))
            for rule in ("flat","allow"):
                score,hist = j.solve(p,rule=rule)
                self.assertEqual(self.certify(p,hist,rule=="flat"), score)
                # Two failures have simple independent certificates. M6 w7
                # gains two R points with at most one eligible eye. M6 w5
                # drops R by two with no eligible eye at the next visit.
                need = []
                for m,path in p.items():
                    for i,(x,y) in enumerate(zip(path,path[1:]),1):
                        if m==6 and (i==7 or (rule=="flat" and i==5)):
                            continue
                        a,b = max(0,y[1]-x[1]),max(0,y[2]-x[2])
                        if y[0]<x[0] and a+b:
                            need.append((a,b))
                # A corrected point in each rising component must have
                # existed at the source. M2 needs a further R point at w6.
                expect = (len(need),1+sum(max(z) for z in need),1+sum(map(sum,need)))
                self.assertEqual(score[1:4],expect)
        self.assertEqual(n,96)

    def test_aligned(self):
        p = series()
        for rule in ("flat","allow"):
            score,hist = j.solve(p,rule=rule,nocross=True)
            self.assertEqual(self.certify(p,hist,rule=="flat"),score)
            self.assertEqual(score,j.solve(p,rule=rule)[0])
            for track in hist.values():
                for x,y in zip(track,track[1:]):
                    for i in (0,2,4):
                        self.assertGreaterEqual((x[i]-y[i])*(x[i+1]-y[i+1]),0)

    def test_separate_S(self):
        # Synthetic constant-R control must recover the previous S-only benchmark.
        p = {m:tuple((v,s,0) for v,s,_ in seq) for m,seq in series().items()}
        self.assertEqual(j.solve(p,guard=False)[0],(7,7,9,9,9))

    def test_m6_and_m2(self):
        p = series()
        for i,k,change in ((7,0,1),(7,2,1),(8,2,-1)):
            temp = dict(p)
            t = list(map(list,p[6]))
            t[i-1][k] += change  # synthetic one-point discrepancy
            temp[6] = tuple(map(tuple,t))
            self.assertEqual(j.solve(temp,rule="allow")[0][1],10)
        self.assertEqual(j.solve(p,rule="allow",skip_early=True)[0][:2],(9,8))
        self.assertEqual(j.solve(p,rule="allow",omit=6)[0][:2],(8,8))
        self.assertEqual(j.solve(p,rule="allow",omit=4)[0][:2],(8,7))
        self.assertEqual(j.solve(p,rule="allow",anchor=1)[0][1],9)
        self.assertEqual(j.solve(p,rule="allow",anchor=2)[0][1],8)
        self.assertEqual(j.solve(p,rule="weak",cut=1)[0][1],10)
        self.assertEqual(j.solve(p,rule="allow",cut=1)[0][1],9)
        self.assertEqual(j.solve(p,rule="allow",cap=2)[0][1],10)

    def test_coupling(self):
        p = series()
        for track in p.values():
            for x,y in zip(track,track[1:]):
                if x[0]>y[0] and (y[1]>x[1] or y[2]>x[2]):
                    self.assertNotEqual(y[1]-x[1],y[2]-x[2])
        for c in (1,2):
            self.assertEqual(j.solve(p,mode="equal",cap=c)[0][1],0)
        self.assertEqual(j.solve(p,mode="clip4",rule="flat")[0][1],6)
        self.assertEqual(j.solve(p,mode="clip4",rule="clear")[0][1],4)
        self.assertEqual(j.solve(p,mode="clip3",rule="flat")[0][1],7)
        self.assertEqual(j.solve(p,mode="clip3",rule="flat",nocross=True)[0][1],6)


if __name__=="__main__":
    unittest.main(argv=[sys.argv[0],*extra])
