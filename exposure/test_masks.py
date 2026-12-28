"""Synthetic checks for the optional mask replay. Requires NumPy and Pillow."""
import unittest
import numpy as np

import masks


class MaskExamples(unittest.TestCase):
    def test_connectivity(self):
        t = np.zeros((9, 9), dtype=bool)
        t[1, 8] = t[2, 0] = t[3, 1] = True
        self.assertEqual(sorted(map(len, masks.components(t))), [1, 2])
        self.assertEqual(list(masks.components(~np.ones_like(t))), [])

    def test_square_without_wrap(self):
        t = np.zeros((15, 15), dtype=bool)
        t[1, 1] = t[12, 9] = True
        x = masks.expand(t)
        for i, j in np.ndindex(t.shape):
            expected = min(max(abs(i-y), abs(j-z)) for y, z in [(1, 1), (12, 9)]) <= 5
            self.assertEqual(x[i, j], expected)

    def test_exclude_cross_class_and_strict(self):
        t = np.zeros((30, 30), dtype=bool)
        t[2, 2:6] = t[11, 11] = t[22, 22] = True
        prior = np.zeros_like(t)
        prior[11, 11] = prior[27, 27] = True
        joint = np.zeros_like(t)
        joint[2, 2] = joint[22, 22] = True
        r = masks.compare(t, prior, masks.expand(prior), joint, t)
        self.assertEqual([r[k] for k in ("target_components", "no_prior_touch",
                         "dual_supported", "strict_supported", "strict_touching_hint")],
                         [3, 2, 2, 1, 1])


if __name__ == "__main__":
    unittest.main()
