"""Fictional schedules and independent enumeration of all ungraded categories."""
import argparse
from itertools import product
from pathlib import Path
from random import Random
import unittest
import missing

HERE = Path(__file__).resolve().parent
ARCHIVE = missing.DEFAULT
SYN = (HERE / "synthetic.csv").read_bytes()


def setUpModule():
    global a
    a = missing.load_archive(ARCHIVE)


def check(data, schedule="0,7,14", v=1, s=1, p=20):
    return missing.run(data, schedule, v, s, p, archive=a)


class Tests(unittest.TestCase):
    def test_example(self):
        report = check(SYN)
        self.assertNotIn("FICTION_", str(report))
        self.assertEqual(report["all"], dict(
            scheduled=[6, 3], v_unavailable=[1, 1], v_measured=[5, 3], v_drop=[5, 3],
            gradable=[1, 1], ungradable=[4, 2], ungradable_detachment=[0, 0],
            erg_assessable=[3, 2], erg_drop=[2, 1], erg_unknown=[2, 1],
            observed_rise=[0, 0], observed_joint=[0, 0], observed_unknown=[0, 0]))
        for key, low, high in (("rise", 1, 2), ("joint", 1, 1), ("unknown", 0, 1)):
            for unit in ("windows", "animals", "eyes"):
                b = report["bounds"][key]
                self.assertEqual((b["min_"+unit], b["max_"+unit]), (low, high))

    def test_different_extrema(self):
        # S = 0,?,1 has exactly one rise. Its ERG comparison can be usable or unknown.
        data = b"\n".join(SYN.splitlines()[:4]).replace(b"64,good", b",missing")
        bounds = check(data)["bounds"]
        for name, lo in (("rise", 1), ("joint", 0), ("unknown", 0)):
            self.assertEqual(bounds[name]["min_windows"], lo)
            self.assertEqual(bounds[name]["max_windows"], 1)
        self.assertEqual(check(data, s=2)["bounds"]["rise"]["min_windows"], 0)

    def test_detachment_and_absent(self):
        data = SYN.replace(b"ungradable,technical", b"ungradable,detachment")
        data = data.replace(b"2,clear,none,95", b"2,partial,detachment,95")
        self.assertEqual(check(data)["all"]["ungradable_detachment"], [2, 1])
        for replacement in (b",,ungradable,technical", b",,missing,absent"):
            lost = data.replace(b"3,,ungradable,detachment", replacement)
            out = check(lost)
            self.assertEqual(out["all"]["v_unavailable"], [3, 2])
            self.assertEqual(out["all"]["v_drop"], [3, 2])
            self.assertEqual(out["bounds"]["joint"]["max_windows"], 0)

    def test_function_quality(self):
        for initial, later, usable, fall in (
            ("99999999.999995,good", "79999999.999996,good", 1, 1),
            ("99999999.999995,good", "79999999.999997,good", 1, 0),
            ("0.000005,good", "0.000004,good", 1, 1), ("0,good", "0,good", 0, 0),
            ("1,good", "0,poor", 0, 0), ("1,poor", "0,good", 0, 0),
            (",missing", "0,good", 0, 0), ("1,good", ",missing", 0, 0)):
            data = (a.HEADER + f"\nT,R,0,4,0,clear,none,{initial}"
                    f"\nT,R,7,0,4,partial,technical,{later}").encode()
            out = check(data, "0,7", 4, 4)
            self.assertEqual(out["all"]["erg_assessable"], [usable, usable])
            self.assertEqual(out["all"]["observed_joint"], [fall, fall])
            self.assertEqual(out["all"]["observed_unknown"], [1-usable, 1-usable])
            self.assertEqual(out["bounds"]["unknown"]["min_windows"], 1-usable)
            self.assertEqual(out["bounds"]["joint"]["max_windows"], fall)

    def test_long_schedule(self):
        text = [f"M,L,{j},{4-j%5},,ungradable,unknown,,missing" for j in range(128)]
        data = "\n".join([a.HEADER, *text]).encode()
        out = check(data, ",".join(map(str, range(128))), s=4)
        self.assertEqual(out["all"]["v_drop"], [102, 1])
        self.assertEqual(out["bounds"]["rise"]["min_windows"], 0)
        # Each group of four eligible edges supports at most two grade-4 rises.
        self.assertEqual(out["bounds"]["rise"]["max_windows"], 51)
        self.assertEqual(out["bounds"]["unknown"]["max_windows"], 51)
        self.assertEqual(out["bounds"]["joint"]["max_windows"], 0)

    def test_against_enumeration(self):
        rng = Random(98231)
        for _ in range(200):
            length = rng.randint(2, 5)
            schedule = ",".join(map(str, range(length)))
            v, s, pct = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 100)
            rows, trials = [], {}
            for animal, side in (("A", "L"), ("A", "R"), ("B", "L")):
                vit, choices, erg = [], [], []
                for j in range(length):
                    vi = rng.choice([0, 1, 2, 3, 4, None])
                    si = rng.choice([0, 1, 2, 3, 4, None, None, None])
                    view = ("ungradable,unknown" if si is None else
                            rng.choice(["clear,none", "partial,technical"]))
                    amp = rng.randint(0, 100)
                    quality = rng.choice(["good", "good", "good", "poor", "missing"])
                    fields = [animal, side, j, vi, si, view, None if quality == "missing" else amp, quality]
                    rows.append(",".join("" if x is None else str(x) for x in fields))
                    choices.append(range(5) if si is None else [si])
                    vit.append(vi)
                    erg.append(amp if quality == "good" else None)
                scores = []
                for path in product(*choices):
                    count = joint = unknown = 0
                    for j in range(length-1):
                        if (None in vit[j:j+2] or vit[j+1] > vit[j]-v or path[j+1] < path[j]+s):
                            continue
                        count += 1
                        if None in erg[j:j+2] or erg[j] == 0:
                            unknown += 1
                        elif erg[j+1]*100 <= erg[j]*(100-pct):
                            joint += 1
                    scores.append((count, joint, unknown))
                trials[animal, side] = scores
            rng.shuffle(rows)
            data = "\n".join([a.HEADER, *rows]).encode()
            report = check(data, schedule, v, s, pct)
            baseline = a.audit(data, schedule, v, s, pct)["all"]
            for key, other in (("gradable", "v_drop"), ("observed_rise", "both"),
                               ("observed_joint", "joint"), ("observed_unknown", "both_unknown")):
                self.assertEqual(report["all"][key], baseline[other])
            for idx, key in enumerate(("rise", "joint", "unknown")):
                for endpoint in (min, max):
                    limits = {eye: endpoint(t[idx] for t in scores) for eye, scores in trials.items()}
                    admitted = [eye for eye, n in limits.items() if n]
                    prefix = endpoint.__name__ + "_"
                    b = report["bounds"][key]
                    self.assertEqual(b[prefix+"windows"], sum(limits.values()))
                    self.assertEqual(b[prefix+"eyes"], len(admitted))
                    self.assertEqual(b[prefix+"animals"], len({eye[0] for eye in admitted}))

    def test_validation(self):
        for bad in (None, True, 1.0, 0, "1", 101):
            for i in range(3):
                params = [1, 1, 20]
                params[i] = bad
                with self.assertRaises(a.Invalid):
                    check(SYN, "0,7,14", *params)
        for data in (SYN.replace(b"3,,ungradable", b"3,5,ungradable"),
                     b"\n".join(SYN.splitlines()[:-1]), b"\xef\xbb\xbf"+SYN):
            with self.assertRaises(a.Invalid):
                check(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    args, rest = parser.parse_known_args()
    ARCHIVE = args.archive
    unittest.main(argv=["test_missing.py", *rest])
