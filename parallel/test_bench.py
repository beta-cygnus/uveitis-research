import copy
import json
from pathlib import Path
import unittest
from bench import forecast
from check import calc, validate

DATA = json.loads((Path(__file__).parent / "observed.json").read_text(encoding="utf8"))


class TimingTests(unittest.TestCase):
    def test_prediction(self):
        stats = calc(DATA)
        t = stats["medians"]
        self.assertAlmostEqual(stats["prediction"], (3*t[2]-t[1])/2)
        self.assertAlmostEqual(t[1]/t[4], 3.595809675031673)
        self.assertTrue(abs(stats["error"]) <= .1)
        self.assertEqual(stats["nmain"], 18)

    def test_scheduling(self):
        self.assertEqual(forecast([1, 1, 1, 1, 4], range(5)), 5)
        self.assertEqual(forecast([1, 1, 1, 1, 4], [4, 0, 1, 2, 3]), 4)
        c = calc(DATA)
        self.assertLessEqual(c["bound"], min(c["heavy"], c["original"]))
        self.assertLess(1 - c["heavy"] / c["original"], .05)

    def test_reject_corruption(self):
        for field in ("test count", "overlap", "run", "order", "release", "incomplete"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                x = copy.deepcopy(DATA)
                r = x["runs"][1]
                if field == "test count":
                    r["jobs"][1][2] += 1
                elif field == "overlap":
                    r["jobs"][1][0] = r["jobs"][0][0]
                elif field == "run":
                    x["runs"].pop()
                elif field == "order":
                    x["runs"][2], x["runs"][3] = x["runs"][3], x["runs"][2]
                elif field == "incomplete":
                    r["elapsed"] -= 1000000000
                else:
                    x["fingerprint"] = ""
                validate(x)


if __name__ == "__main__":
    unittest.main()
