"""Small direct checks of selection, equal budgets, ties and blank completions."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import unittest

import reread as rr

PAIRS = rr.PAIRS


def direct(rows, cut):
    """Independent reference using six observed grades and explicit tied subsets."""
    group = [(max(r[:2]), max(r[2:4]), max(r[4:])) for r in rows]
    low = [(a, b, h) for a, b, h in group if b < cut]
    k = sum(a >= cut for a, b, h in low)
    hits = sum(a >= cut and h >= cut for a, b, h in low)
    reference = Counter()
    if k == 0:
        reference[0] = 1
    else:
        for b in range(cut):
            above = [h for _, x, h in low if x > b]
            pool = [h for _, x, h in low if x == b]
            if len(above) < k <= len(above) + len(pool):
                for tie in combinations(pool, k-len(above)):
                    reference[sum(value >= cut for value in [*above, *tie])] += 1
    avg = F(sum(reference.elements()), sum(reference.values()))
    return dict(high=sum(h >= cut for _, _, h in group), candidates=len(low),
                candidate_high=sum(h >= cut for _, _, h in low), k=k, history_hits=hits,
                history_missed=sum(a < cut <= h for a, b, h in low),
                gain_min=hits-max(reference), gain_mean=hits-avg, gain_max=hits-min(reference)), reference


class Checks(unittest.TestCase):
    def test_all_observed_ties(self):
        for rows in rr.read(PAIRS).values():
            clean = [r for r in rows if None not in r]
            for cut in (3, 4):
                actual = rr.evaluate([rr.states(r, cut)[0] for r in clean], cut)
                expected, ways = direct(clean, cut)
                self.assertEqual({k: actual[k] for k in expected}, expected)
                self.assertEqual(actual["yield_frequency"],
                                 " ".join(f"{n}:{ways[n]}" for n in sorted(ways)))
                self.assertEqual(actual["history_other"] + actual["history_hits"], actual["k"])
                self.assertEqual(actual["fixed"] + actual["take_tied"], actual["k"])

    def test_ties_exhaustive(self):
        # Rank all possible k-subsets directly for 4 eligible records.
        for grades in product(range(3), repeat=4):
            for k in range(5):
                rows = [(i < k, b, i % 2 == 1) for i, b in enumerate(grades)]
                result = rr.evaluate(rows, 3)
                options = list(combinations(range(4), k))
                score = lambda ids: sum(grades[i] for i in ids)
                best = max(map(score, options))
                counts = Counter(sum(i % 2 for i in ids) for ids in options if score(ids) == best)
                self.assertEqual(result["d27_min"], min(counts))
                self.assertEqual(result["d27_max"], max(counts))
                self.assertEqual(result["d27_mean"], F(sum(counts.elements()), sum(counts.values())))

    def test_joint_blanks(self):
        rows = [(None, 1, 0, 1, 3, 0), (4, 3, None, 1, 1, None),
                (0, 0, 2, 1, None, 0), (3, 1, 0, 1, 1, 4)]
        for cut in (3, 4):
            observed = rr.limits(product(*(rr.states(r, cut) for r in rows)), cut)
            values = []
            for grades in product(range(5), repeat=4):
                x = iter(grades)
                filled = [tuple(next(x) if s is None else s for s in row) for row in rows]
                values.append(direct(filled, cut)[0])
            truth = {k+"_"+s: f(r[k] for r in values)
                     for k in values[0] for s, f in (("lo", min), ("hi", max))}
            self.assertEqual(observed, truth)

    def test_selection_does_not_use_histology(self):
        for rows in rr.read(PAIRS).values():
            for cut in (3, 4):
                selections = []
                for h in (0, 4):
                    state = [rr.states(r[:4] + (h, h), cut)[0][:2] for r in rows if None not in r]
                    selections.append(rr.select(state, cut))
                self.assertEqual(*selections)

    def test_side_and_row_order(self):
        for rows in rr.read(PAIRS).values():
            def observed(table):
                return rr.evaluate([rr.states(r, 3)[0] for r in table if None not in r], 3)
            swapped = [(b, a, d, c, f, e) for a, b, c, d, e, f in reversed(rows)]
            self.assertEqual(observed(rows), observed(swapped))

    def test_released_files(self):
        for name, text in rr.derive(rr.read(PAIRS)).items():
            self.assertEqual((rr.HERE / name).read_text(encoding="ascii"), text)


if __name__ == "__main__":
    p = argparse.ArgumentParser(allow_abbrev=False, add_help=False)
    p.add_argument("--pairs", type=Path, default=PAIRS)
    args, rest = p.parse_known_args()
    PAIRS = args.pairs
    unittest.main(argv=[__file__, *rest])
