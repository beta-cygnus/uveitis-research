"""Synthetic in-memory timing fixtures. No trials, timers or saved results."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import check


def seal(log):
    body = {k: v for k, v in log.items() if k != "digest"}
    log["digest"] = sha256(json.dumps(body, separators=(",", ":"), sort_keys=True).encode()).hexdigest()
    return log


def fixture():
    # Deliberately extreme warm-up. The 16 measured times are 12, 6, 4 and 3 s.
    runs = [dict(workers=int(n), block=b, elapsed_ns=(500 if b == 0 else 12//int(n))*10**9,
                 output_sha256="a"*64, commands=166, tests=256)
            for b, order in enumerate(("4", "1243", "2314", "3421", "4132")) for n in order]
    return dict(format="shipping-1", start="2000-01-01T00:00:00Z", end="2000-01-01T00:10:00Z",
                plan_sha256="b"*64, runner_sha256="c"*64, manifest_sha256=check.MANIFEST,
                runtime=check.VERSIONS.copy(), runs=runs)


class Replay(unittest.TestCase):
    def setUp(self):
        self.out = self.enterContext(redirect_stdout(StringIO()))
        pins = {"Plan.md": "b"*64, "measure.py": "c"*64}
        self.enterContext(patch.object(check, "digest", lambda f: pins[f.name]))

    def test_warmup_excluded_and_seconds(self):
        self.assertEqual(check.verify(seal(fixture())),
                         {b: {1: 12, 2: 6, 3: 4, 4: 3} for b in range(1, 5)})

    def test_clock_output_inventory_and_order(self):
        for key, value in (("elapsed_ns", -1), ("elapsed_ns", 0), ("elapsed_ns", True),
                           ("output_sha256", "d"*64), ("commands", 165), ("tests", 255),
                           ("workers", 4), ("block", 2)):
            d = fixture()
            d["runs"][1][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                check.verify(seal(d))
        for end in ("1999-12-31T23:00:00Z", "2000-01-01T00:09:55Z"):
            d = fixture()
            d["end"] = end  # 595 s cannot contain 600 s of sequential work.
            with self.subTest(end=end), self.assertRaises(ValueError):
                check.verify(seal(d))

    def test_integrity(self):
        d = seal(fixture())
        d["runs"][1]["elapsed_ns"] += 1
        with self.assertRaises(ValueError):
            check.verify(d)
        for field in ("runner_sha256", "plan_sha256", "manifest_sha256"):
            d = fixture()
            d[field] = "f"*64
            with self.subTest(field=field), self.assertRaises(ValueError):
                check.verify(seal(d))

    def test_distinct_forecasts(self):
        # Prior f=1/5. Paired B/A values 1/2, 9/10, 7/10 and 6/5 give median 4/5.
        a = dict(count=152, commands_sha256="demo", trees={"C": 1},
                 runs=[dict(phase="main", tree="C", n=n, elapsed=t+offset)
                       for n, t in enumerate((100, 60, 40, 30), 1) for offset in (-2, -1, 1, 20)])
        b = dict(commands="demo", tree=1,
                 runs=[dict(phase="pair", n=4, block=i, label=k, elapsed=t)
                       for i, pair in enumerate(((2, 1), (10, 9), (100, 70), (50, 60)), 1)
                       for k, t in zip("AB", pair)])
        files = {"metrics.json": json.dumps(a).encode(), "order.json": json.dumps(b).encode()}
        with patch.object(Path, "read_bytes", lambda f: files[f.name]), \
                patch.object(check, "digest", lambda f: check.HISTORY[f.name]):
            forecasts = check.historical(Path("fictional"))
        self.assertEqual(forecasts["fixed"], {1: 1, 2: F(3, 5), 3: F(7, 15), 4: F(2, 5)})
        self.assertEqual(forecasts["transfer"], {1: 1, 2: F(3, 5), 3: F(2, 5), 4: F(6, 25)})

    def test_signed_error_and_inclusive_cutoff(self):
        times = check.verify(seal(fixture()))
        model = {"toy": {2: F(11, 20), 3: F(3, 10), 4: F(275001, 1000000)}}
        check.stats(times, model)
        text = self.out.getvalue()
        self.assertIn("toy 2 6.60000 +10.000% True", text)
        self.assertIn("toy 3 3.60000 -10.000% True", text)
        self.assertIn("toy 2/3, refit 2/2", text)  # Error just above +10% must fail before rounding.

    def test_block_deletion_changes_preference(self):
        times = check.verify(seal(fixture()))
        for block, v in enumerate((2, 3, 5, 6), 1):
            times[block][4] = F(v)
        check.stats(times, {})
        check.stats(times, {}, 1)
        check.stats(times, {}, 4)
        text = self.out.getvalue()
        self.assertIn("All blocks, fastest 3,4,", text)
        self.assertIn("Omit block 1, fastest 3,", text)
        self.assertIn("Omit block 4, fastest 4,", text)


if __name__ == "__main__":
    unittest.main()
