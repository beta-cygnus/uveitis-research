"""Offline consistency checks, including identity and field-loss challenges."""
import unittest
from decimal import Decimal
from compare import load, match, ratio, phenotype, tables, observations
from heldout import partition, tables as held_tables
from rebuild import pivot, OUTCOMES


class MouseControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x = load()
        cls.links = match(cls.x)

    def test_separation(self):
        old, new = partition(self.x)
        self.assertEqual((len(old), len(new)), (726, 4595))
        self.assertFalse({r["mouse"] for r in old} & {r["mouse"] for r in new})
        self.assertEqual(sum(len(t) for t in self.links.values()), 532)
        self.assertTrue(all(self.x[j]["sex"] == self.x[i]["sex"] and
                            self.x[j]["day"] == self.x[i]["day"]
                            for i, group in self.links.items() for j in group))

    def test_malformed_raw_pair(self):
        left = dict(specimen_id="A", external_sample_id="mouse", experiment_id="Y",
                    observation_id="O1", parameter_stable_id="JAX_ERG_012_001",
                    procedure_stable_id="JAX_ERG_003", data_point=100)
        right = dict(left, observation_id="O2", parameter_stable_id="JAX_ERG_010_001", data_point=70)
        self.assertEqual(pivot([right, left], OUTCOMES)["A"][1], {"light_L": 100, "light_R": 70})
        for bad in (dict(right, external_sample_id="other"), dict(right, observation_id="O1"),
                    dict(right, experiment_id="Z"), dict(right, parameter_stable_id="JAX_ERG_012_001"),
                    dict(right, procedure_stable_id="JAX_ERG_002"), dict(right, data_point=float("nan"))):
            with self.assertRaises(ValueError):
                pivot([left, bad], OUTCOMES)

    def test_cannot_impute_fellow_or_wave(self):
        row = dict(light_R=Decimal("80"), light_L=Decimal("100"), dark_L=Decimal(100), dark_R=None)
        self.assertEqual(ratio(row, "light"), Decimal(".8"))
        self.assertEqual(ratio(row, "light", "L"), Decimal("1.25"))
        self.assertIsNone(ratio(row, "dark", "L"))
        self.assertIsNone(ratio(dict(row, dark_R=Decimal("0")), "dark"))
        with self.assertRaises(ValueError):
            ratio(row, "light", "?")

    def test_loss_of_grade(self):
        r = dict(proc="IMPC_EYE_001", gap="2", lens="present left eye",
                 cornea="absent", retina="normal", vitreous="normal")
        self.assertEqual(phenotype(r), ("lens", "L"))
        for override in (dict(gap="-1"), dict(gap="8"), dict(cornea="present left eye"),
                         dict(retina="no data left eye"), dict(vitreous="no data right eye"),
                         dict(lens="present both eyes"), dict(lens="no data right eye")):
            self.assertIsNone(phenotype(dict(r, **override))[1])

    def test_counts(self):
        expected = {("lens", "light"): (127, 61, 29), ("lens", "dark"): (127, 66, 29),
                    ("cornea", "light"): (63, 31, 14), ("cornea", "dark"): (63, 29, 15)}
        for (kind, wave), counts in expected.items():
            obs = list(observations(self.x, self.links, "IMPC_EYE_001", kind, wave))
            self.assertEqual((len(obs), sum(v < 1 for _, _, v, _ in obs),
                              sum(v <= Decimal(".8") for _, _, v, _ in obs)), counts)
        by = tables(self.x)["comparisons.csv"]
        self.assertEqual([(row[3], row[7], row[12]) for row in by if row[:3] ==
                          ["IMPC_EYE_001", "lens", "light"] and row[4] == "all"
                          and row[3] != "same"], [("first", 60, 76), ("last", 60, 60)])

    def test_reserved_totals(self):
        rows = held_tables(self.x)["reserved.csv"]
        data = {(t[0], t[1]): t[2:6] for t in rows[1:]}
        self.assertEqual(data["dark", "all"], [4048, 2396, 1647, 5])
        self.assertEqual(data["light", "all"], [4578, 2215, 2362, 1])
        self.assertEqual(data["dark", "no shared date or litter"], [2155, 1280, 873, 2])
        self.assertEqual(data["light", "both conditions"], [4035, 1950, 2084, 1])


if __name__ == "__main__":
    unittest.main()
