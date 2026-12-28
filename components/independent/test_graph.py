"""Exhaustive toy checks. All records below are synthetic."""
import unittest
from fractions import Fraction
from itertools import pairwise, product

from graph import SCORES, Visit, best, fraction_bound, graph, states


def project(t):
    return Visit(sum(t[:3]), sum(min(4, x) for x in t[:3]), *t[3:])


def labeled(totals, score, cap, terminal):
    """Direct enumeration from the six raw component totals, preserving sides."""
    use = {"total": (0, 1, 2, 3, 4, 5), "omit_S": (0, 1, 2, 4, 5),
           "omit_SR": (0, 1, 2, 4), "vitreous": (4,)}[score]
    options = []
    for idx, val in enumerate(totals):
        limit = cap if idx == 3 else 4
        options.append([x for x in range(limit+1) if 0 <= val-x <= limit])
    pairs = set()
    for left in product(*options):
        right = tuple(t-x for t, x in zip(totals, left))
        if terminal and 3 in (left[3], right[3]):
            continue
        pairs.add(tuple((eye[3], sum(eye[i] for i in use)) for eye in (left, right)))
    return pairs


def brute(toy, score, cap, k, restricted, terminal=False):
    visits = [labeled(t, score, cap, terminal and w == len(toy)-1)
              for w, t in enumerate(toy)]
    answers = set()
    for history in product(*visits):
        n = d = 0
        for u, v in pairwise(history):
            changes = [(u[j][1]-v[j][1], v[j][0]-u[j][0]) for j in (0, 1)]
            if restricted and sum(gap for gap, rise in changes) < k:
                continue
            d += sum(gap >= k for gap, rise in changes)
            n += sum(gap >= k and rise >= k for gap, rise in changes)
        answers.add((n, d))
    return answers


class TestGraph(unittest.TestCase):
    def check_result(self, graphs, expected):
        for sign in (1, -1):
            self.assertEqual(best(graphs, sign), max(expected, key=lambda p: (sign*p[0], p[1])))
            positive = [(n, d) for n, d in expected if d]
            target = max(positive, key=lambda p: (sign*Fraction(*p), p[1])) if positive else None
            self.assertEqual(fraction_bound(graphs, sign), target)

    def test_projection(self):
        for trio in product(range(9), repeat=3):
            vals = (*trio, 0, 0, 0)
            expected = {tuple(sorted(p)) for p in labeled(vals, "total", 3, False)}
            self.assertEqual(set(states(project(vals), "total", 3)), expected)

    def test_two_mice(self):
        mouse1 = [(8, 6, 0, 2, 7, 8), (8, 7, 0, 4, 4, 7), (8, 5, 0, 3, 2, 8)]
        mouse2 = [(8, 8, 0, 0, 0, 1), (8, 8, 0, 2, 1, 0), (8, 8, 0, 5, 0, 0)]
        for cap, k in ((3, 1), (3, 2), (4, 1)):
            for score, restricted in product(SCORES, [False, True]):
                args = score, cap, k, restricted
                with self.subTest(case=args):
                    groups = [(mouse1, cap == 3), (mouse2, False)]
                    graphs = [graph(list(map(project, t)), *args, terminal) for t, terminal in groups]
                    sets = [brute(t, *args, terminal) for t, terminal in groups]
                    self.check_result(graphs, {(a+c, b+d) for (a, b), (c, d) in product(*sets)})

    def test_denominator(self):
        # The only possible drops coincide with one rising S. Histories
        # without any decline must not turn a defined lower ratio into 0.
        v = Visit(0, 0, 0, 1, 0)
        w = Visit(0, 0, 6, 1, 0)
        self.check_result([graph([v, w], "vitreous", 3, 1, False)], {(0, 0), (1, 1)})
        self.check_result([graph([v, w], "vitreous", 3, 1, True)], {(0, 0)})

    def test_terminal(self):
        v = Visit(0, 0, 3, 0, 0)
        self.assertEqual(states(v, "vitreous", 3, True), [((1, 0), (2, 0))])
        self.assertEqual(len(states(v, "vitreous", 4)), 2)


if __name__ == "__main__":
    unittest.main()
