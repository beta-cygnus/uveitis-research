import unittest
from itertools import product
from fractions import Fraction
from compare import get_data, flags, join, results, counts, CUTS, LEVELS


class Repeated(unittest.TestCase):
    def test_boundaries_and_magnitude(self):
        self.assertEqual(flags(100,100,80,80,20), ((True,False,False), (True,False,False)))
        self.assertEqual(flags(100,100,100,125,20), ((False,True,True), (False,False,False)))
        self.assertFalse(any(any(pair) for pair in flags(100,100,100,100,0)))
        with self.assertRaises(ValueError):
            flags(1,2,0,4,20)

    def test_all_ratios_and_permutations(self):
        for a,b,c,d in product((1,4,5,10,20,25),repeat=4):
            for t in CUTS:
                f = flags(a,b,c,d,t)
                q = (Fraction(c,a),Fraction(c,d),Fraction(c*b,a*d))
                self.assertEqual(f[0],tuple(x < 1 if t == 0 else x <= Fraction(100-t,100) for x in q))
                self.assertEqual(f,flags(b,a,d,c,t)[::-1])
                self.assertEqual(f,flags(7*a,7*b,7*c,7*d,t))
                self.assertFalse(f[0][1] and f[1][1])
                self.assertFalse(f[0][2] and f[1][2])

    def test_record_integrity(self):
        data = get_data()
        self.assertEqual(len(data),3*5*len(LEVELS))
        with self.assertRaises(ValueError):
            join(data[:-1],"key")
        with self.assertRaises(ValueError):
            join(data+[data[-1]],"name")
        for rec in results(data):
            n = rec["rabbits"]
            self.assertEqual(sum(v for k,v in rec.items() if k.startswith("n_")),2*n)
            for j, field in enumerate(("temporal","fellow","ratio")):
                self.assertEqual(rec[field], rec[field+"_animals"]+rec[field+"_both"])
                self.assertEqual(rec[field],sum(v for k,v in rec.items() if k.startswith("n_") and k[j+2]=="1"))
            for field in ("fellow","ratio"):
                self.assertEqual(rec[field+"_both"],0)
                self.assertEqual(rec[field+"_disagree"],rec[field]+rec["temporal"]-2*rec[field+"_and_temporal"])

    def test_sessions(self):
        data = get_data()
        for link, first, expected in [
            ("key",1,(0,1,1,0,0)),("name",1,(0,1,1,0,0)),("stable",1,(0,1,1,0,0)),
            ("key",2,(3,1,3,0,2)),("name",2,(4,1,3,0,2)),("stable",2,(1,1,2,0,1))]:
            r = counts(join(data,link),first,"3",20)
            self.assertEqual(tuple(r[k] for k in ("temporal","fellow","ratio",
                                                   "fellow_and_temporal","ratio_and_temporal")),expected)
            self.assertEqual((r["day_min"],r["day_max"]), (31,32) if first==1 else (10,10))


if __name__ == "__main__":
    unittest.main()
