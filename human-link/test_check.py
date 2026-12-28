"""Run python -B test_check.py. Uses only aggregate counts and toy margins."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, permutations, product
import unittest

import check
import qualification as q
import serial_grades


class AggregateTests(unittest.TestCase):
    def test_arithmetic(self):
        with redirect_stdout(StringIO()):
            check.run()
            q.run()
            serial_grades.run()

    def test_two_eye_orders(self):
        self.assertEqual(serial_grades.aggregate({(0,1):1,(1,2):1}),
                         {(1,1,0),(2,1,1),(2,2,0),(3,2,1)})

    def test_small_bilateral_tables_by_permutation(self):
        right = (0,0,1,2,2)
        left = (0,1,1,1,2)
        expected = set()
        for order in set(permutations(left)):
            pairs = list(zip(right,order))
            expected.add((sum(0 in p for p in pairs),sum(min(p)<2 for p in pairs),
                          sum(0 in p and 2 not in p for p in pairs),sum(2 not in p for p in pairs)))
        self.assertEqual(check.people((2,1,2),(1,3,1)),expected)

    def test_margins_preserved(self):
        for table in check.bilateral(check.RIGHT, check.LEFT):
            self.assertEqual(tuple(map(sum,table)),check.RIGHT)
            self.assertEqual(tuple(map(sum,zip(*table))),check.LEFT)
        with self.assertRaises(ValueError):
            list(check.bilateral((1,2,1),(2,0,0)))

    def test_opacity_by_subsets(self):
        for n in range(1,7):
            for a,b in product(range(n+1),repeat=2):
                fixed = set(range(a))
                options = (set(x) for x in combinations(range(n),b))
                self.assertEqual(q.opacity(n,a,b),{(len(y-fixed),n-len(y|fixed)) for y in options})

    def test_quantile_inequalities(self):
        for n in range(3,101):
            lo,hi = q.bracket(n,115,133)
            self.assertEqual(lo,(n+3)//4)
            self.assertEqual(hi,n//2)
        self.assertEqual(q.bracket(380,115,133),(95,190))
        with self.assertRaises(ValueError):
            q.bracket(400,125,133)
        with self.assertRaises(ValueError):
            q.bracket(400,115,125)


if __name__ == "__main__":
    unittest.main()
