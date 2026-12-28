"""Synthetic and exhaustive checks for the local persistence audit."""
import argparse
import itertools
import json
import unittest
from pathlib import Path

import persist


HERE = Path(__file__).resolve().parent
SOURCE = persist.DEFAULT


class TestPersistence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = persist.load_archive(SOURCE)
        cls.example = (HERE / "synthetic.csv").read_bytes()

    def run_audit(self, data, schedule="0,7,14", *thresholds):
        return persist.audit(data, schedule, *thresholds, archive=self.a)

    def single(self, suffix, *thresholds):
        data = (self.a.HEADER + "\nQ,L,0,3,0,clear,none,100,good\n"
                "Q,L,7,2,2,clear,none,80,good\nQ,L,14," + suffix).encode()
        return self.run_audit(data, "0,7,14", *thresholds)["all"]

    def test_example(self):
        report = self.run_audit(self.example)
        self.assertNotIn("FICTION", json.dumps(report))
        self.assertEqual([report[k] for k in ("animals", "eyes", "rows")], [2, 3, 9])
        c = report["all"]
        self.assertEqual(c, {
            "clear_both": [3, 2], "no_next": [0, 0], "eligible": [3, 2],
            "next_missing": [0, 0], "next_ungradable": [1, 1], "next_partial": [0, 0],
            "next_clear": [2, 1], "retained": [1, 1], "below": [1, 1],
            "retained_upper": [2, 2], "retained_assessable": [1, 1],
            "retained_joint": [1, 1], "retained_unknown": [0, 0]})
        self.assertEqual(report["by_interval"][0], dict(start=0, end=7, next=14, counts=c))
        self.assertIsNone(report["by_interval"][1]["next"])
        self.assertTrue(all(x == [0, 0] for x in report["by_interval"][1]["counts"].values()))
        head, *rows = self.example.splitlines()
        self.assertEqual(report, self.run_audit(b"\r\n".join([head] + rows[::-1])))

    def test_archive_agreement(self):
        for data in (self.example, (SOURCE / "synthetic.csv").read_bytes()):
            for v, s, e in itertools.product((1, 2, 4), (1, 2, 4), (1, 20, 100)):
                ref = self.a.audit(data, "0,7,14", v, s, e)
                new = self.run_audit(data, "0,7,14", v, s, e)
                self.assertEqual(ref["by_visibility"]["clear"]["both"], new["all"]["clear_both"])

    def test_followup_view_and_visibility(self):
        for view in (",,missing,absent", ",,ungradable,unknown", ",0,partial,technical"):
            c = self.single(view + ",,missing")
            self.assertEqual(c["next_" + view.split(",")[2]], [1, 1])
            self.assertEqual(c["retained_upper"], [1, 1])
            self.assertEqual(c["below"], [0, 0])
            self.assertEqual(c["retained"], [0, 0])
        c = self.single(",1,clear,none,,missing", 1, 2, 20)
        self.assertEqual(c["below"], [1, 1])
        self.assertEqual(c["retained_upper"], [0, 0])

    def test_erg_on_initial_pair_only(self):
        for initial, result in ((b",0,good", "retained_unknown"),
                                (b",100,poor", "retained_unknown"),
                                (b",,missing", "retained_unknown"),
                                (b",100,good", "retained_joint"),
                                (b",99.999999,good", "retained_assessable")):
            data = self.example.replace(b",100,good", initial)
            c = self.run_audit(data)["all"]
            self.assertEqual(c[result], [1, 1])
            self.assertEqual(c["retained_joint"][0], int(result == "retained_joint"))

    def test_end_of_schedule_and_no_bridging(self):
        head, x, y, z = self.example.splitlines()[:4]
        data = b"\n".join([head, x, y])
        c = self.run_audit(data, "0,7")["all"]
        self.assertEqual(c["no_next"], [1, 1])
        self.assertEqual(c["eligible"], [0, 0])
        self.assertEqual(c["retained_upper"], [0, 0])
        data += b"\nFICTION_A,L,8,,,missing,absent,,missing\n" + z
        c = self.run_audit(data, "0,7,8,14")["all"]
        self.assertEqual(c["next_missing"], [1, 1])
        self.assertEqual(c["retained"], [0, 0])

    def test_repeated_eyes_and_windows(self):
        rows = [f"A,{eye},{t},{4-t},{t},clear,none,,missing"
                for t in range(5) for eye in "LR"]
        data = "\n".join([self.a.HEADER] + rows).encode()
        c = self.run_audit(data, "0,1,2,3,4")["all"]
        self.assertEqual(c["clear_both"], [8, 1])
        self.assertEqual(c["no_next"], [2, 1])
        self.assertEqual(c["retained_unknown"], [6, 1])
        self.assertEqual(c["retained_upper"], [6, 1])

    def test_all_grade_combinations(self):
        for va, vb, sa, sb, sc in itertools.product(range(5), repeat=5):
            x, y, z = (self.a.Visit(v, s, "clear", "none", None, "missing")
                       for v, s in ((va, sa), (vb, sb), (None, sc)))
            for v, s in ((1, 1), (2, 3), (4, 4)):
                c = tuple(persist.classify(self.a, x, y, z, v, s, 20))
                event = vb <= va - v and sb >= sa + s
                self.assertEqual("eligible" in c, event)
                self.assertEqual("retained" in c, event and sc >= sa + s)
                self.assertEqual("below" in c, event and sc < sa + s)

    def test_bad_inputs(self):
        for data in (self.example.replace(b",2,clear", b",5,clear"),
                     self.example.replace(b",14,", b",7,"),
                     b"\n".join(self.example.splitlines()[:-1])):
            with self.assertRaises(self.a.Invalid):
                self.run_audit(data)
        for thresholds in ((0, 1, 20), (1, True, 20), (2, 1, 101)):
            with self.assertRaises(self.a.Invalid):
                self.run_audit(self.example, "0,7,14", *thresholds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False, add_help=False)
    parser.add_argument("--archive", type=Path, default=SOURCE)
    args, rest = parser.parse_known_args()
    SOURCE = args.archive
    unittest.main(argv=[__file__, *rest])
