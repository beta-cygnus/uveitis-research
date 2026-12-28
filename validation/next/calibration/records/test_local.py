"""Offline CLI checks, with real archived labels in memory for arithmetic QA only."""
import csv
from io import StringIO
import json
from pathlib import Path
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import local
import observed

SAMPLE = local.HERE / "fictional.csv"
EXAMPLE = SAMPLE.read_text(encoding="ascii")


def small(a, b, c, d):
    return local.HEADER + f"\nSAMPLE,L,0,1,{a},{b},yes\nSAMPLE,L,1,1,{c},{d},yes\n"


def profile(rows):
    return "\n".join([local.HEADER, *rows])


def totals(result):
    return tuple(result["by_result"][k]["comparisons"] for k in local.LABELS)


class Offline(unittest.TestCase):
    def test_fixture(self):
        self.assertEqual((local.HERE / "blank.csv").read_text().strip(), local.HEADER)
        r = local.audit(EXAMPLE, 5, 0)
        self.assertTrue(r["fictional"])
        self.assertEqual(r["total"], dict(comparisons=4, eyes=2, animals=2))
        self.assertEqual((r["steps"], r["later_visits"]), (2, 2))
        self.assertEqual(totals(r), (1, 1, 1, 1))
        self.assertEqual(r["max_finite_min_uv"], "7")
        backwards = profile(reversed(EXAMPLE.splitlines()[1:])).replace("\n", "\r\n")
        self.assertEqual(local.audit(backwards, "5.00", "0"), r)
        paired = EXAMPLE.replace("DEMO_B", "DEMO_A")
        self.assertEqual(local.audit(paired, 5, 0)["total"]["animals"], 1)

    def test_ties_and_impossible(self):
        r = local.audit(small(9, 9, 7, 8), 100, 0)
        self.assertEqual(totals(r), (0, 0, 0, 1))
        self.assertIsNone(r["max_finite_min_uv"])
        self.assertEqual(totals(local.audit(small(9, 9, 7, 7), 0, 0)), (1, 0, 0, 0))
        self.assertEqual(totals(local.audit(small(12, 4, 10, 2), 2, 0)), (0, 1, 0, 0))
        data = small(1, 4, 4, 6)
        result = local.audit(data, "3.333333", 0)
        self.assertEqual(result["max_finite_min_uv"], "10/3")
        self.assertEqual(totals(result), (0, 0, 1, 0))
        self.assertEqual(totals(local.audit(data, "3.333334", 0)), (0, 1, 0, 0))

    def test_error_boundary(self):
        data = small(9, 9, 11, 11) + "SAMPLE,L,0,2,11,11,yes\nSAMPLE,L,1,2,9,9,yes"
        self.assertEqual(totals(local.audit(data, 0, 10)), (1, 0, 0, 0))
        self.assertEqual(totals(local.audit(data, 0, "9.999999")), (0, 0, 1, 0))

    def test_invalid(self):
        text = small(1, 2, 3, 4)
        bad = ["", local.HEADER, text+"\n", text.replace("\n", "\r"),
               text+text.splitlines()[2], text.replace(",L,", ",R,", 1),
               text.replace("SAMPLE", "DEMO_SAMPLE", 1), EXAMPLE.replace(",L,1,", ",L,3,", 2),
               EXAMPLE.replace(",0,1,", ",0,3,", 1), "x"*(local.MAX_BYTES+1)]
        for initial, options in {
            "animal": ["Animal", "animal,", "\ufeffanimal"],
            "SAMPLE": ["=ABC", "-AA", "", "A B", "A\x00", "Aa", '"A"', "A"*25],
            ",L,": [",OD,", ",l,", ",M,"], ",yes": [",no", ",Yes", ",yes,", ","],
            ",0,1,": [",1,1,", ",0,0,", ",-1,1,", ",00,1,", ",10000,1,"],
            ",3,4,": [",,4,", ",0,4,", ",3,-4,", ",3,NaN,", ",3,1000000,",
                      ",1e2,4,", ",3,4.0000001,", ",3,04,"],
        }.items():
            bad.extend(text.replace(initial, replacement) for replacement in options)
        for invalid in bad:
            with self.assertRaises(ValueError) as ctx:
                local.audit(invalid, "1", "0")
            self.assertNotIn("SAMPLE", str(ctx.exception))
        for u, e in [(-1, 0), (0, "50.000001"), (0, "1e2"), ("-0", 9),
                     (None, 0), ("", ""), (1.0, 0), ("1,2", "0")]:
            with self.assertRaises(ValueError):
                local.audit(text, u, e)

    def test_limits(self):
        def make(eyes, steps):
            return profile(f"A{k},L,{v},{s},1,2,yes"
                           for k in range(eyes) for v in (0, 1) for s in range(1, steps+1))
        self.assertEqual(totals(local.audit(make(64, 16), 0, 50)), (64, 0, 0, 0))
        for data in (make(65, 16), make(1, 17)):
            with self.assertRaises(ValueError):
                local.audit(data, 0, 50)

    def test_cli(self):
        out = StringIO()
        args = ["local.py", str(SAMPLE), "--offset-uv", "5", "--error-pct", "0"]
        with patch.object(sys, "argv", args+["--json"]), redirect_stdout(out):
            local.main()
        self.assertEqual(json.loads(out.getvalue()), local.audit(EXAMPLE, 5, 0))
        self.assertNotIn("DEMO_A", out.getvalue())
        for bad in [args[:-2], ["local.py", "PRIVATE_NONEXISTENT.csv", *args[2:]]]:
            errors = StringIO()
            with patch.object(sys, "argv", bad), redirect_stderr(errors), self.assertRaises(SystemExit) as ctx:
                local.main()
            self.assertEqual(ctx.exception.code, 2)
            self.assertNotIn("PRIVATE", errors.getvalue())

    def test_archived_arithmetic_only(self):
        # Temporary "yes" flags exercise the numeric path. These are not quality judgements.
        with (Path(observed.__file__).parent/"results.csv").open(encoding="ascii") as f:
            refs = {(r["animal"], int(r["pct"])): r["min_u_uv"] for r in csv.DictReader(f)
                    if r["reference"] == "printed"}
        keys = sorted({k[0] for k in refs})
        self.assertEqual(len(keys), 11)
        rows = {k: [] for k in keys}
        with (observed.PIG/"printed.csv").open(encoding="ascii") as f:
            for r in csv.DictReader(f):
                code = r["animal"]
                if code in keys and r["eye"] == "OD" and r["adapt"] == "DA" and 3 <= int(r["step"]) <= 6:
                    v = {"base": 0, "later": 1}[r["visit"]]
                    rows[code].append(f"{code},R,{v},{r['step']},{r['a_uv']},{r['b_uv']},yes")
        for code, records in rows.items():
            self.assertEqual(len(records), 8)
            for pct in (0, 5, 10, 20):
                report = local.audit(profile(records), 20, pct)
                self.assertEqual(report["max_finite_min_uv"], refs[code, pct] or None)
                self.assertNotIn(code, json.dumps(report))
        data = profile(row for values in rows.values() for row in values)
        for pct, expected in [(0, (0, 0, 0, 11)), (10, (6, 3, 1, 1)),
                              (25, (9, 1, 0, 1)), (30, (9, 1, 1, 0)), (50, (11, 0, 0, 0))]:
            r = local.audit(data, 20, pct)
            self.assertEqual(totals(r), expected)
            self.assertEqual(r["total"], dict(comparisons=11, eyes=11, animals=11))


if __name__ == "__main__":
    unittest.main()
