"""Test the runner on fictional times and outputs without timing the research queue."""
from collections import Counter
import contextlib
from hashlib import sha256
import io
from itertools import permutations
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import replay as r


INPUTS = [("runner", "e" * 64)]


def fake_batch(run, jobs, order):
    # One, two, three and four workers follow an exact serial fraction of 1/4.
    # Timings are intentionally unrelated to the order or to actual files.
    wall = 3 * r.NS + 9 * r.NS // jobs
    return wall, {cmd: (1 + len(cmd), sha256(cmd.encode()).hexdigest()) for cmd in order}


class TestReplay(unittest.TestCase):
    def setUp(self):
        with patch.object(r, "batch", side_effect=fake_batch), contextlib.redirect_stdout(io.StringIO()):
            self.data = r.collect(None, INPUTS)

    def test_manifest(self):
        self.assertEqual(len(r.BASE), 35)
        self.assertEqual(sum(command.endswith(".py") for command in r.BASE), 34)
        self.assertEqual(r.BASE[-1], "tool/qa.cjs")
        self.assertNotIn("regional/check.py", r.COMMANDS)
        self.assertEqual(len(set(r.COMMANDS)), len(r.COMMANDS))

    def test_balanced_mirrored_order(self):
        self.assertEqual((len(r.SCHEDULE), r.SCHEDULE[0]), (33, 1))
        widths = r.SCHEDULE[1:]
        self.assertEqual(widths[:16], widths[16:][::-1])
        blocks = [widths[i:i+4] for i in range(0, 32, 4)]
        for block in blocks:
            self.assertEqual(sorted(block), [1, 2, 3, 4])
        for position in zip(*blocks):
            self.assertEqual(Counter(position), Counter({i: 2 for i in range(1, 5)}))
        adjacent = Counter(pair for block in blocks for pair in zip(block, block[1:]))
        self.assertEqual(adjacent, Counter({pair: 2 for pair in permutations(range(1, 5), 2)}))

    def test_order_pilot_exclusion_and_forecast(self):
        self.data["runs.csv"][0] = ("0", "1", "99.000000000")
        times, pilot = r.verify(self.data, INPUTS)
        self.assertEqual(times[1], [12*r.NS]*8)
        self.assertEqual(times[2], [15*r.NS//2]*8)
        n = len(r.COMMANDS)
        jobs = self.data["jobs.csv"]
        self.assertEqual([x[2] for x in jobs[:n]], list(r.COMMANDS))
        order = sorted(r.COMMANDS, key=lambda c: (-len(c), c))
        self.assertEqual([x[2] for x in jobs[n:2*n]], order)
        self.assertEqual(r.priority(pilot), order)
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            r.report(times)
        self.assertIn("fraction 0.250000", stream.getvalue())
        self.assertIn("5.250000 +0.00", stream.getvalue())

    def test_reject_wrong_inputs_and_tampering(self):
        with self.assertRaises(ValueError):
            r.verify(self.data, [("runner", "c" * 64)])
        for file, row, column, bad in (
            ("jobs.csv", -1, 4, "0"*64), ("jobs.csv", 0, 4, "BAD"),
            ("jobs.csv", 1, 2, "wrong.py"), ("jobs.csv", 0, 1, "2"),
            ("runs.csv", 2, 1, "3"), ("jobs.csv", 4, 3, "0.0"),
            ("runs.csv", 1, 2, "0.000000001"), ("runs.csv", 1, 2, "0.000000100"),
        ):
            copy = {key: list(value) for key, value in self.data.items()}
            changed = list(copy[file][row])
            changed[column] = bad
            copy[file][row] = tuple(changed)
            with self.subTest(file=file, row=row, column=column, bad=bad), self.assertRaises(ValueError):
                r.verify(copy, INPUTS)
        self.data["jobs.csv"].pop()
        with self.assertRaises(ValueError):
            r.verify(self.data, INPUTS)

    def test_csv_roundtrip_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            location = Path(folder) / "output"
            r.export(location, self.data)
            self.assertEqual(r.load(location), self.data)
            with self.assertRaises(ValueError):
                r.export(location, self.data)
            (location / "jobs.csv").write_text("wrong header\n", encoding="utf8")
            with self.assertRaises(ValueError):
                r.load(location)

    def test_launch_directory_arguments_and_digest(self):
        root = Path("example")
        with patch.object(r.shutil, "which", return_value="node"), patch.object(r.subprocess, "run") as run:
            launch = r.launcher(root)
            run.return_value = subprocess.CompletedProcess([], 0, b"ab", b"c")
            first = launch("kiel/check.py")[1]
            self.assertEqual(run.call_args.kwargs["cwd"], root / "kiel")
            self.assertEqual(run.call_args.args[0][1:], ["-B", "-S", "-X", "utf8", "check.py"])
            self.assertNotIn("PYTHONOPTIMIZE", run.call_args.kwargs["env"])
            launch("flow.py --check")
            self.assertEqual(run.call_args.args[0][-2:], ["flow.py", "--check"])
            run.return_value = subprocess.CompletedProcess([], 0, b"a", b"bc")
            second = launch("tool/qa.cjs")[1]
            self.assertNotEqual(first, second)
            self.assertEqual(run.call_args.kwargs["cwd"], root / "tool")
            self.assertEqual(run.call_args.args[0], ["node", "qa.cjs"])
            run.return_value = subprocess.CompletedProcess([], 1, b"", b"")
            with self.assertRaises(RuntimeError):
                launch("assignment.py")

    def test_thread_queue_preserves_submission_order(self):
        for width in range(1, 5):
            _, rows = r.batch(lambda c: (1, c), width, r.COMMANDS)
            self.assertEqual(list(rows), list(r.COMMANDS))
            self.assertEqual(list(rows.values()), [(1, c) for c in r.COMMANDS])


if __name__ == "__main__":
    unittest.main()
