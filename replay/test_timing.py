"""Synthetic arithmetic and timing-log consistency checks. No simulations."""
from itertools import permutations
import unittest
from unittest.mock import patch
import timing


class TimingChecks(unittest.TestCase):
    def test_heldout_formula(self):
        for fraction in (0., .05, .25, .5, .9, 1.):
            def elapsed(workers):
                return 18 * (fraction + (1. - fraction) / workers)
            fitted, heldout = timing.fit(elapsed(1), elapsed(2))
            self.assertAlmostEqual(fitted, fraction)
            self.assertAlmostEqual(heldout, elapsed(4))
            self.assertAlmostEqual(heldout, (3 * elapsed(2) - elapsed(1)) / 2)
        self.assertLess(timing.fit(10, 4)[0], 0)
        self.assertGreater(timing.fit(10, 11)[0], 1)

    def test_order(self):
        self.assertCountEqual(timing.ORDERS, permutations((1, 2, 4)))

    @patch.object(timing, "fingerprint", return_value={})
    def test_detect_malformed_log(self, _):
        def trial(w):
            return dict(workers=w, wall_ns=160//w, case_ns=[20]*8)
        def data():
            blocks = [[trial(w) for w in order] for order in timing.ORDERS]
            return dict(schema="scenario-batch-v1", files={}, warmup=trial(2),
                        blocks=blocks, elapsed_ns=2000)
        timing.validate(None, data())
        for bad in (dict(elapsed_ns=1), dict(files={"unexpected": 1}), dict(blocks=[]),
                    dict(warmup=trial(1))):
            with self.assertRaises(ValueError):
                timing.validate(None, {**data(), **bad})
        for bad in (dict(case_ns=[1]), dict(workers=4), dict(wall_ns=159),
                    dict(case_ns=[-1]*8)):
            fixture = data()
            fixture["blocks"][0][0].update(bad)
            with self.assertRaises(ValueError):
                timing.validate(None, fixture)


if __name__ == "__main__":
    unittest.main()
