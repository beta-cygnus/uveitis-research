"""Small independent checks of minimum cost, exact witness ordering and infeasibility."""
import heapq
from itertools import pairwise, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "proof"))
import proof

CASES = ("free", "a", "b", "c", "ac", "bc")
# Synthetic sequences of (bilateral V, bilateral S), limit, V threshold, terminal count.
SCENARIOS = (
    (((0, 0),), 0, 1, 0),
    (((2, 0), (1, 1), (0, 2)), 1, 1, 0),
    (((2, 0), (0, 2)), 2, 2, 0),
    (((1, 0), (0, 1), (1, 1)), 0, 1, 0),
    (((7, 5), (0, 6)), 2, 4, 2),
    (((0, 1), (0, 0), (0, 1)), 1, 2, 0),
    (((1, 3), (0, 3)), 1, 2, 1),
    (((0, 3), (0, 3)), 2, 4, 2),
    (((0, 2), (3, 2), (1, 3)), 2, 3, 0),
    (((0, 2), (3, 2), (1, 3), (0, 4)), 2, 3, 0),
)


def permitted(x, y, case, required):
    dv, ds, dt = (tuple(y[i]-x[i] for i in (j, j+1)) for j in (0, 2, 4))
    if "c" in case and any(min(d) < 0 < max(d) for d in (dv, ds)):
        return False
    if "a" in case and any(t < 0 <= s for s, t in zip(ds, dt)):
        return False
    if "b" in case and min(dt) < 0:
        return False
    strict = not any(dt) and min(ds) >= 0 and all(v < 0 for v,s in zip(dv, ds) if s)
    return required is None or required == strict


def reference(layers, flags, case, terminal):
    """Ordinary uniform-cost search. Queue all arrivals, settle only on removal."""
    heap = [(0, 0, (), ())]
    settled = set()
    while heap:
        cost, i, last, trail = heapq.heappop(heap)
        if (i, last) in settled:
            continue
        settled.add((i, last))
        if i == len(layers):
            if last[2:4].count(3) == terminal:
                return cost, trail
            continue
        for dest, _ in layers[i]:
            if i and not permitted(last, dest, case, flags.get(i-1)):
                continue
            charge = sum(s != t for s,t in zip(dest[2:4], dest[4:]))
            heapq.heappush(heap, (cost+charge, i+1, dest, trail+(dest,)))
    return None


def trials():
    for path, limit, cut, end in SCENARIOS:
        layers = tuple(proof.states(v, s, limit, cut) for v,s in path)
        ids = [i for i, (a,b) in enumerate(pairwise(path)) if a[0] > b[0] and a[1] < b[1]]
        for case in CASES:
            for bits in product((False, True), repeat=len(ids)):
                yield path, layers, dict(zip(ids, bits)), case, limit, cut, end


class TestPaths(unittest.TestCase):
    def test_full_arrival_search(self):
        feasible = impossible = 0
        for path, layers, flags, case, limit, cut, end in trials():
            with self.subTest(path=path, flags=flags, case=case, end=end):
                wanted = reference(layers, flags, case, end)
                got = proof.shortest(layers, flags, case, end)
                self.assertEqual(got, wanted)
                self.assertEqual(proof.shortest([row[::-1] for row in layers], flags, case, end), wanted)
                if wanted is None:
                    impossible += 1
                else:
                    proof.audit(path, got, flags, case, limit, cut, end)
                    feasible += 1
        self.assertEqual((feasible, impossible), (94, 26))

    def test_state_fees(self):
        for path, limit, cut, _ in SCENARIOS:
            for v, s in path:
                layer = proof.states(v, s, limit, cut)
                self.assertTrue(layer)
                self.assertEqual(len(layer), len({x for x, _ in layer}))
                for x, fee in layer:
                    self.assertEqual(fee, int(x[4] > x[2])+int(x[5] > x[3]))

    def test_tie_priorities(self):
        # Appending the fourth layer makes state three internal instead of terminal.
        # Equal-cost terminal states sort by state then trail. For equal-cost paths
        # into a fixed state, the whole preceding trail decides the tie.
        layers = [proof.states(v, s, 2, 3) for v,s in ((0, 2), (3, 2), (1, 3), (0, 4))]
        self.assertEqual(proof.shortest(layers[:3], {1:True}, "bc", 0),
                         (1, ((0,0,1,1,1,1), (0,3,1,1,1,2), (0,1,1,2,1,2))))
        self.assertEqual(proof.shortest(layers, {1:True, 2:False}, "bc", 0),
                         (1, ((0,0,0,2,0,2), (3,0,0,2,1,2), (1,0,1,2,1,2), (0,0,2,2,2,2))))


if __name__ == "__main__":
    unittest.main()
