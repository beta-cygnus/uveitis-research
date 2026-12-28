"""Synthetic chronology and ordering tests only. Starts no processes or measured runs."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
import schedule as s


def fixture():
    commands = [["a.py"], ["b.cjs"], ["c.cjs"], ["d.cjs"]]
    data = dict(format="full-queue-v1", design=s.PLAN, orders=s.orders(1, 1, 2),
                commands=commands, count=4, commands_sha256=s.digest(commands), classes=[1, 1, 2],
                fingerprint="0"*64, plan_sha256="1"*64, runner_sha256="2"*64, files=8,
                start_utc="2026-01-01T00:00:00+00:00", end_utc="2026-01-01T00:01:00+00:00",
                tests=[3, 0, 0, 0], runs=[])
    for phase, block, n, label in s.PLAN:
        jobs = [None]*4
        for i, j in enumerate(data["orders"][label]):
            jobs[j] = [i*4, (i+1)*4, data["tests"][j]]
        data["runs"].append(dict(phase=phase, block=block, n=n, label=label, elapsed=17, jobs=jobs))
    return data


class Queue(unittest.TestCase):
    def test_design(self):
        self.assertEqual(len(s.PLAN), 25)
        self.assertEqual([tuple(sorted(row)) for row in zip(*s.BLOCKS)], [tuple("1234")]*4)
        self.assertEqual(sorted(x+y for row in s.BLOCKS for x, y in zip(row, row[1:])),
                         sorted(a+b for a in "1234" for b in "1234" if a != b))
        self.assertEqual(s.PAIRS, ("AB", "BA", "BA", "AB"))

    def test_positions_and_permutation(self):
        for sizes in ((1, 1, 1), (3, 7, 4), (128, 6, 3)):
            orders = s.orders(*sizes)
            self.assertEqual(sorted(orders["B"]), orders["A"])
        self.assertEqual([orders["B"].index(i)+1 for i in range(128, 137)],
                         [7, 19, 30, 43, 55, 66, 1, 37, 73])

    def test_overlap(self):
        x = fixture()
        # Penultimate run is A. Simultaneous browser jobs are allowed only in A.
        x["runs"][-2]["jobs"][3][0] = 9
        x["digest"] = s.digest(x)
        s.validate(x)
        self.assertEqual(s.overlap(x["runs"][-2]["jobs"]), 2)
        self.assertEqual(s.overlap(x["runs"][0]["jobs"]), 1)

    def test_incomplete_or_inconsistent(self):
        for reason in ("lock", "concurrency", "clock", "counts", "incomplete", "index", "order", "seal"):
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                x = fixture()
                y = x["runs"][1]
                if reason == "lock":
                    x["runs"][0]["jobs"][3][0] = 1
                if reason == "concurrency":
                    y["jobs"][1][0] = 1
                if reason == "clock":
                    y["jobs"][2][1] = 18
                if reason == "counts":
                    y["jobs"][0][2] += 1
                if reason == "incomplete":
                    x["runs"].pop()
                if reason == "index":
                    x["commands"][1] = ["f.cjs"]
                if reason == "order":
                    y["label"] = "A"
                x["digest"] = s.digest(x)
                if reason == "seal":
                    y["elapsed"] += 1
                s.validate(x)


if __name__ == "__main__":
    unittest.main()
