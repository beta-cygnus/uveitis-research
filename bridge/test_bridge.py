"""Offline regression tests on small artificial archives. Run python -B -S test_bridge.py."""
import unittest
from fractions import Fraction
from itertools import pairwise, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cost
import screen as sc
from input import Visit


def toy(values, mouse="M1", start=1):
    return [Visit(mouse, w, 0, 0, s, v, 0) for w, (v, s) in enumerate(values, start)]


def histories(rows, cap=3, k=1, coherent=False):
    """Enumerate whole paths directly, independently of the state graph and bitsets."""
    choices = []
    for r in rows:
        limit = 2 if (r.mouse, r.week, cap) == ("M6", 12, 3) else cap
        choices.append([((a, b), (r.vitreous-a, r.structure-b))
                        for a, b in product(range(5), range(limit+1))
                        if 0 <= r.vitreous-a <= 4 and 0 <= r.structure-b <= limit])
    result = set()
    for path in product(*choices):
        delta = [[(v-w, t-s) for (v, s), (w, t) in zip(x, y)] for x, y in pairwise(path)]
        if coherent and any(min(z) < 0 < max(z) for d in delta for z in zip(*d)):
            continue
        result.add(tuple(sum(min(p) >= k for p in d) for d in delta))
    return result


class Screening(unittest.TestCase):
    def test_opposite_sides_and_thresholds(self):
        self.assertEqual(sc.event((2, 0, 0, 1), (0, 0, 0, 3), 1), 0)
        self.assertEqual(sc.event((2, 0, 2, 0), (0, 1, 0, 2), 1), 2)
        self.assertEqual(sc.event((2, 0, 2, 0), (0, 1, 0, 2), 2), 1)

    def test_policy_signs(self):
        # Three decreases by one, F ties, T increases despite a one-grade V fall.
        a, b = Visit("M1", 1, 3, 3, 1, 2, 0), Visit("M1", 2, 2, 2, 2, 1, 2)
        self.assertEqual({k for k, v in sc.criteria(a, b, 1, 2).items() if v},
                         {"three_down", "three_no_rise", "F_flat", "F_no_rise", "possible", "all"})
        # F rises by one, T ties. Both bilateral thresholds are inclusive.
        c = b._replace(three=3, layer=0)
        self.assertEqual({k for k, v in sc.criteria(a, c, 0, 1).items() if v},
                         {"three_flat", "three_no_rise", "T_flat", "T_no_rise",
                          "V_fall", "S_rise", "either", "both", "all"})

    def test_terminal_condition_and_pruning(self):
        t = toy([(4, 3)]*3, "M6", 10)
        for cap, coherent, first, last in [(3, True, {1, 2}, {1, 2}),
                                            (3, False, set(range(4)), {1, 2}),
                                            (4, True, set(range(4)), set(range(4)))]:
            g = sc.graph(t, cap, 1, coherent)
            self.assertEqual([{x[1] for x in g.states[j]} for j in (0, -1)], [first, last])
        with self.assertRaisesRegex(ValueError, "No history"):
            sc.graph(toy([(4, 3), (4, 7)]), 3, 1, False)

    def test_zero_denominator_and_unavailable_coverage(self):
        g = sc.graph(toy([(2, 2)]*3), 3, 1, True)
        r = sc.summary([g], "possible")
        self.assertEqual((r["reviewed"], r["total_max"], r["possible_pairs"]), (0, 0, 1))
        self.assertFalse(any(key.startswith("frac_") for key in r))
        self.assertEqual(cost.book([cost.profiles(g)], "all_mice"), {})
        self.assertEqual(cost.book([cost.profiles(g)], "unrestricted"), {0: (0, 0, 0, 0, 0, (0,))})

    def test_caption_excludes_incident_intervals(self):
        g = sc.graph(toy([(1, 1)]*6, "M6", 3), 3, 1, False)
        r = sc.count_rows([g], "all", "caption")
        self.assertEqual((r["windows"], r["visits"], r["eye_visits"]), (2, 4, 8))
        self.assertEqual(sc.count_rows([g], "all", "M6")["windows"], 0)

    def test_reviewed_visits_do_not_imply_selected_windows(self):
        g = sc.graph(toy([(3, 0), (1, 1), (2, 1), (1, 2)]), 3, 1, False)
        r = sc.summary([g], "both")
        self.assertEqual((r["visits"], r["reviewed"], r["missed_max"]), (4, 2, 1))
        self.assertEqual(cost.worst(g, 0b111), 0)  # Budget analysis uses all bought endpoints.

    def test_joint_support_and_ratio(self):
        toys = [toy([(4, 0), (2, 2), (2, 2)]), toy([(1, 4), (4, 4), (1, 6)], "M2")]
        for spec in sc.SCENARIOS.values():
            chains = [sc.graph(t, *spec) for t in toys]
            paths = [histories(t, *spec) for t in toys]
            for key in ("both", "possible", "T_down", "F_flat", "all"):
                with self.subTest(spec=spec, key=key):
                    joint = {(0, 0)}
                    for g, vectors in zip(chains, paths):
                        keep = [f[key] for f in sc.flags(g)]
                        pairs = {(sum(p), sum(x for x, b in zip(p, keep) if not b)) for p in vectors}
                        encoded = sc.possible(g, key)
                        self.assertEqual(encoded, sum(1 << (133*d+n) for d, n in pairs))
                        joint = {(a+d, b+n) for a, b in joint for d, n in pairs}
                    r = sc.summary(chains, key)
                    self.assertEqual(r["possible_pairs"], len(joint))
                    for prefix, values in (("total", [d for d, n in joint]),
                                           ("kept", [d-n for d, n in joint]),
                                           ("missed", [n for d, n in joint])):
                        self.assertEqual((r[prefix+"_min"], r[prefix+"_max"]), (min(values), max(values)))
                    ratios = [(Fraction(n, d), d, n) for d, n in joint if d]
                    if ratios:
                        for tag, func in (("min", min), ("max", max)):
                            value = func(f for f, d, n in ratios)
                            den, num = max((d, n) for f, d, n in ratios if f == value)
                            self.assertEqual((r[f"frac_{tag}_d"], r[f"frac_{tag}_n"]), (den, num))


def schedules(rows):
    """Price every subset, including wasteful visits. No endpoint pruning."""
    paths = histories(rows)
    possible = {i for i, col in enumerate(zip(*paths)) if any(col)}
    reports = {i for i, (a, b) in enumerate(pairwise(rows))
               if a.vitreous > b.vitreous and a.structure < b.structure}
    for mask in range(1 << len(rows)):
        bought = {i for i in range(len(rows)) if mask & (1 << i)}
        kept = {i for i in possible if {i, i+1} <= bought}
        loss = max(sum(n for i, n in enumerate(p) if i not in kept) for p in paths)
        anchor = any((rows[i].mouse, rows[i].week) == ("M4", 7) for i in kept)
        rank = (loss, -len(kept), -int(anchor), -int(bool(kept)), -len(kept & reports))
        yield rank, mask, reports <= kept


class Budget(unittest.TestCase):
    def test_conflicting_local_maxima(self):
        t = toy([(1, 4), (4, 4), (1, 6)])
        g = sc.graph(t, 3, 1, False)
        self.assertEqual(g.maximum, [1, 2])
        self.assertEqual(cost.worst(g, 0), 2)
        for mask in range(4):
            ref = max(sum(x for i, x in enumerate(p) if not mask & (1 << i)) for p in histories(t))
            self.assertEqual(cost.worst(g, mask), ref)

    def test_all_schedules_against_optimizer(self):
        toys = [toy([(4, 0), (2, 2), (2, 2)], "M2"),
                toy([(0, 0)]*6 + [(6, 3), (1, 4), (4, 4), (1, 6)], "M4")]
        options = [cost.profiles(sc.graph(t, 3, 1, False)) for t in toys]
        ref = {k: {} for k in ("unrestricted", "force_M4", "all_mice", "all_seven")}
        seen = 0
        for (r, i, a), (s, j, b) in product(*(schedules(t) for t in toys)):
            seen += 1
            rank = tuple(x+y for x, y in zip(r, s))
            used = i.bit_count()+j.bit_count()
            item = (rank, used, (i, j))
            for mode, ok in zip(ref, (True, rank[2] == -1, rank[3] == -2, a and b)):
                if ok:
                    ref[mode][used] = min(item, ref[mode].get(used, item))
        self.assertEqual(seen, 8192)
        for mode, brute in ref.items():
            records = cost.book(options, mode)
            for budget in range(14):
                with self.subTest(mode=mode, budget=budget):
                    expected = min((v for c, v in brute.items() if c <= budget), default=None)
                    got = min(((v[:5], c, v[5]) for c, v in records.items() if c <= budget), default=None)
                    self.assertEqual(got, expected)


if __name__ == "__main__":
    unittest.main()
