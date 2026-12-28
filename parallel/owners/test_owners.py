"""Small positive and negative tests for the published schedule certificates."""
import argparse
import unittest
from pathlib import Path
from owners import SOURCE, load, witness, certify


class TestOwners(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.owners, cls.deps = load(SOURCE)

    def test_attainment(self):
        for k in range(3):
            plan = witness(k)
            self.assertEqual(certify(plan,self.owners,self.deps,k), (18-k,[6,10][:k]))
            self.assertEqual(sum(not t for row in plan for t in row), 15-4*k)
            self.assertEqual(plan[-1], [11,0,0,0])

    def test_transfer_limit(self):
        with self.assertRaisesRegex(ValueError, "Transfer"):
            certify(witness(2),self.owners,self.deps,1)

    def test_precedence_even_within_a_step(self):
        plan = witness(2)
        # Move Y08 to the step of its prerequisite Y30, without changing ownership.
        plan[9][1], plan[10][1] = 8, 0
        with self.assertRaisesRegex(ValueError, "Prerequisite"):
            certify(plan,self.owners,self.deps,2)

    def test_duplicate_and_capacity(self):
        plan = witness(0)
        plan[-1][1] = 4
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            certify(plan,self.owners,self.deps,0)
        plan = witness(2)
        plan[-1].append(0)
        with self.assertRaisesRegex(ValueError, "capacity"):
            certify(plan,self.owners,self.deps,2)

    def test_wrong_lower_bound(self):
        changed = {**self.deps, 13:set()}
        with self.assertRaisesRegex(ValueError, "chain"):
            certify(witness(2),self.owners,changed,2)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--tasks", type=Path, default=SOURCE)
    SOURCE = cli.parse_args().tasks
    unittest.main(argv=["test_owners"])
