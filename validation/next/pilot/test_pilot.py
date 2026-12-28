"""Synthetic cases only. Run python -B -S test_pilot.py."""
import contextlib
from io import StringIO
import json
from pathlib import Path
import unittest

import pilot

HERE = Path(__file__).resolve().parent
FILE = HERE / "synthetic.csv"
RAW = FILE.read_bytes().replace(b"\r\n", b"\n")
DAYS = "14,21"


def change(raw, n, **edits):
    rows = raw.decode().splitlines()
    fields = rows[n].split(",")
    for key, value in edits.items():
        fields[pilot.HEADER.split(",").index(key)] = value
    rows[n] = ",".join(fields)
    return "\n".join(rows).encode()


def one(prior="unknown"):
    return change(b"\n".join(RAW.splitlines()[:5]), 4, prior=prior)


class Pilot(unittest.TestCase):
    def test_sample(self):
        d = pilot.audit(RAW, DAYS)
        for group, name, eyes, mice in [
            ("coverage", "roster", 12, 6), ("coverage", "comparable_H", 10, 5),
            ("coverage", "comparable_V", 7, 4), ("coverage", "both_comparable", 5, 3),
            ("horizontal", "visible_to_absent", 8, 4), ("horizontal", "visible_both", 1, 1),
            ("horizontal", "absent_both", 1, 1), ("horizontal", "different_region", 1, 1),
            ("missing_images", "V0", 1, 1), ("missing_images", "V1", 1, 1),
            ("late_V_after_H_loss", "visible", 3, 2), ("exceptions", "comparable_V_pair", 2, 2),
            ("exceptions", "hyaloid_flagged", 1, 1), ("exceptions", "no_hyaloid_flag", 2, 1),
            ("prior_among_exceptions", "missed", 1, 1), ("prior_among_exceptions", "noted", 1, 1),
            ("prior_among_exceptions", "unknown", 1, 1),
        ]:
            self.assertEqual(d[group][name], dict(eyes=eyes, mice=mice))
        for name in ("disagreement", "uncertain", "missing", "inadequate", "absent"):
            self.assertEqual(d["late_V_after_H_loss"][name]["eyes"], 1)
        for group, total in [("horizontal", 12), ("late_V_after_H_loss", 8),
                             ("prior_among_exceptions", 3)]:
            self.assertEqual(sum(v["eyes"] for v in d[group].values()), total)

    def test_reorder_crlf(self):
        first, *rows = RAW.splitlines()
        shuffled = b"\r\n".join([first, *reversed(rows)])
        self.assertEqual(pilot.audit(shuffled, DAYS), pilot.audit(RAW, DAYS))

    def test_coverage(self):
        for n in (1, 2, 4):
            for edits, status in [
                (dict(region=""), "unverified_region"), (dict(masked="no"), "unmasked"),
                (dict(masked="unknown"), "unmasked"), (dict(view_b="unread", call_b=""), "unread"),
                (dict(view_a="inadequate", call_a=""), "inadequate"),
                (dict(call_a="uncertain"), "uncertain"),
                (dict(call_a="visible", call_b="absent"), "disagreement"),
            ]:
                d = pilot.audit(change(one(), n, **edits), DAYS)
                group = "horizontal" if n < 3 else "late_V_after_H_loss"
                self.assertEqual(d[group][status]["eyes"], 1)
                self.assertEqual(d["exceptions"]["all"]["eyes"], 0)

    def test_horizontal_landmarks_and_reverse(self):
        bad = pilot.audit(change(one(), 2, region="OTHER"), DAYS)
        self.assertEqual(bad["horizontal"]["different_region"]["eyes"], 1)
        reverse = change(change(one(), 1, call_a="absent", call_b="absent"),
                         2, call_a="visible", call_b="visible")
        self.assertEqual(pilot.audit(reverse, DAYS)["horizontal"]["absent_to_visible"]["eyes"], 1)

    def test_vertical_context(self):
        altered = change(one(), 3, region="OTHER")
        d = pilot.audit(change(altered, 4, hyaloid="unknown"), DAYS)
        self.assertEqual(d["exceptions"]["comparable_V_pair"]["eyes"], 0)
        self.assertEqual(d["exceptions"]["hyaloid_unknown"]["eyes"], 1)

    def test_original_review(self):
        for prior in pilot.PRIOR:
            d = pilot.audit(one(prior), DAYS)
            self.assertEqual(d["prior_among_exceptions"]["missed"]["eyes"], int(prior == "missed"))
        for n, edits in [(1, dict(masked="no")), (2, dict(region="OTHER")),
                         (4, dict(call_a="absent")), (4, dict(call_a="uncertain"))]:
            self.assertRaises(pilot.Invalid, pilot.audit, change(one("missed"), n, **edits), DAYS)

    def test_schedule_and_joins(self):
        for days in ("1,2", "21,14", "14,14", "014,21", "14,1000000", "14", "14,21,28"):
            self.assertRaises(pilot.Invalid, pilot.audit, RAW, days)
        for edits in [dict(study="OTHER"), dict(eye="R"), dict(eye="OS"),
                      dict(animal="OTHER"), dict(day="14"), dict(line="V"),
                      dict(image="EX01"), dict(image="EX04"), dict(image="")]:
            self.assertRaises(pilot.Invalid, pilot.audit, change(one(), 2, **edits), DAYS)
        self.assertRaises(pilot.Invalid, pilot.audit, RAW + RAW.splitlines()[1], DAYS)
        self.assertRaises(pilot.Invalid, pilot.audit, b"\n".join(RAW.splitlines()[:-1]), DAYS)

    def test_no_invented_calls(self):
        for edits in [dict(view_b="unread"), dict(view_a="inadequate"), dict(call_b=""),
                      dict(hyaloid=""), dict(prior="unknown"), dict(masked="true"),
                      dict(call_a="0"), dict(animal="=X"), dict(image="A/B"), dict(line="v")]:
            self.assertRaises(pilot.Invalid, pilot.audit, change(one(), 1, **edits), DAYS)
        self.assertRaises(pilot.Invalid, pilot.audit, change(one(), 4, prior=""), DAYS)
        self.assertRaises(pilot.Invalid, pilot.audit, change(RAW, 7, region="X"), DAYS)

    def test_format(self):
        blank = (HERE / "blank.csv").read_bytes()
        self.assertEqual(blank.decode().strip(), pilot.HEADER)
        for raw in (blank, RAW+b"\n", RAW+b",", RAW.replace(b"14", b" 14"),
                    b"\xef\xbb\xbf"+RAW, RAW.replace(b"\n", b"\r"), RAW+b"\x00",
                    b"x"*(pilot.MAX_BYTES+1)):
            self.assertRaises(pilot.Invalid, pilot.audit, raw, DAYS)

    def test_cli_aggregate_only(self):
        for extra in ([], ["--json"]):
            with contextlib.redirect_stdout(StringIO()) as out:
                self.assertEqual(pilot.main([str(FILE), "--days", DAYS]+extra), 0)
            for token in ("FICTION_ONLY", "FAKE", "EX01", "SHIFT", "DISC", str(FILE)):
                self.assertNotIn(token, out.getvalue())
            if extra:
                result = json.loads(out.getvalue())
                self.assertEqual(result.pop("review_context"),
                                 {"days": [14, 21], "fictional_marker_present": True})
                self.assertEqual(result, pilot.audit(RAW, DAYS))
        with contextlib.redirect_stderr(StringIO()) as err:
            self.assertEqual(pilot.main(["PRIVATE_CODE.csv", "--days", DAYS]), 2)
        self.assertNotIn("PRIVATE_CODE", err.getvalue())


if __name__ == "__main__":
    unittest.main()
