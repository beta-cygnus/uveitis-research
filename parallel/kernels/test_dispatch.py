"""Submission and reporting checks without launching any verifier child or browser."""
from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


def load(path):
    spec = spec_from_file_location(path.stem, path)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ROOT = Path(__file__).resolve().parents[2]
v = load(ROOT/"verify.py")
schedule = load(ROOT/"parallel"/"schedule"/"schedule.py")


class Fixture:
    """Synchronous dummy executor. Check lock coverage during each call."""
    def __init__(self, failure):
        self.failure, self.log, self.locks = failure, [], []

    def lock(self):
        from threading import Lock
        self.locks.append(Lock())
        return self.locks[-1]

    def execute(self, task, root, node, env):
        self.log.append((task, any(gate.locked() for gate in self.locks)))
        return (0, "synthetic") if task[0] == self.failure else (1, None)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def submit(self, fn, *args):
        value = fn(*args)
        class Done:
            def result(self):
                return value
        return Done()


class Dispatch(unittest.TestCase):
    def run_mock(self, flags, failure=None):
        fake, buf = Fixture(failure), StringIO()
        with patch.object(v, "ThreadPoolExecutor", return_value=fake), patch.object(v, "Lock", fake.lock), \
                patch.object(v, "execute", fake.execute), patch.object(v.shutil, "which", return_value="node"), \
                patch.object(sys, "argv", ["verify.py", "--root", str(ROOT), *flags]), redirect_stdout(buf):
            status = v.main()
        self.assertEqual(status, int(bool(failure)))
        lines = buf.getvalue().splitlines()
        return fake, lines

    def test_all_modes(self):
        for flags in ([], ["--python-only"], ["--browser"]):
            full = "--browser" in flags
            tasks = v.commands("--python-only" in flags, full)
            initial = list(range(len(tasks)))
            py = len(v.commands(True,False))
            nonbrowser = len(v.commands(False,False))
            for n in (1,2,3,4):
                with self.subTest(flags=flags, workers=n):
                    use_b = full and n == 4
                    order = schedule.orders(py, nonbrowser-py, len(tasks)-nonbrowser)["B"] if use_b else initial
                    fake, lines = self.run_mock([*flags, "--jobs", str(n)])
                    self.assertEqual(fake.log, [(tasks[i], use_b and i>=nonbrowser) for i in order])
                    self.assertEqual(len(fake.locks), int(use_b))
                    self.assertEqual([s.split()[1] for s in lines[:-1]], [t[0] for t in tasks])
                    self.assertEqual(lines[-1], f"{len(tasks)}/{len(tasks)} commands passed, "
                                     f"{len(tasks)} unit tests, 0 failures.")

    def test_original_152_order(self):
        data = json.loads((ROOT/"parallel"/"kernels"/"metrics.json").read_text(encoding="utf8"))
        tasks = data["commands"]
        core = tuple(" ".join(t) for t in tasks[:140-len(v.EXAMPLES)])
        with patch.object(v, "CORE", core):
            self.assertEqual(v.commands(False, True), tasks)
            fake, _ = self.run_mock(["--browser", "--jobs", "4"])
            self.assertEqual(fake.log, [(tasks[i], i >= 148) for i in data["orders"]["B"]])

    def test_list_and_failed_browser(self):
        tasks = v.commands(False, True)
        fake, lines = self.run_mock(["--browser", "--list"])
        self.assertFalse(fake.log)
        self.assertEqual([line.split()[-len(t):] for line,t in zip(lines[:-1],tasks,strict=True)], tasks)
        name = tasks[-1][0]
        fake, lines = self.run_mock(["--browser", "--jobs", "4"], name)
        self.assertEqual(lines[-2], "FAIL "+name+" synthetic")
        self.assertEqual(lines[-1], f"{len(tasks)-1}/{len(tasks)} commands passed, "
                         f"{len(tasks)-1} unit tests, 1 failures.")
        self.assertEqual(len(fake.log), len(tasks))


if __name__ == "__main__":
    unittest.main()
