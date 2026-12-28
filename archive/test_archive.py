"""Tests use invented records only. No network or result files."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from archive import HEADER, Invalid, audit

HERE = Path(__file__).resolve().parent
SYNTH = (HERE / "synthetic.csv").read_bytes()
FIRST = "Fake_1,L,0,4,0,clear,none,100,good"
LAST = "Fake_1,L,7,3,1,clear,none,80,good"


def data(*rows):
    return ("\n".join((HEADER, *rows)) + "\n").encode("ascii")


def pair(start=FIRST, end=LAST, **kw):
    return audit(data(start, end), "0,7", **kw)["all"]


class TestArchive(unittest.TestCase):
    def test_known(self):
        out = audit(SYNTH, "0,7,14")
        self.assertEqual([out[k] for k in ("animals", "eyes", "rows")], [5, 7, 21])
        self.assertEqual(out["all"], {
            "scheduled": [14,5], "imaging_missing": [2,1], "ungradable": [1,1],
            "v_blank": [1,1], "paired": [10,4], "v_drop": [7,4], "s_rise": [7,4],
            "both": [6,3], "erg_missing": [1,1], "erg_poor": [1,1], "erg_zero": [2,2],
            "assessable": [6,3], "erg_drop": [4,2], "both_assessable": [3,1],
            "joint": [2,1], "both_unknown": [3,2], "joint_upper": [5,3]})
        self.assertEqual(out["visits"]["reason_whiteout"], [1,1])
        self.assertEqual(out["visits"]["v_blank"], [2,2])
        for name, n, j in (("clear",5,1), ("partial",3,0), ("improved",2,1),
                           ("worsened",1,0), ("unavailable",3,0)):
            x = out["by_visibility"][name]
            self.assertEqual((x["scheduled"][0], x["joint"][0]), (n,j))
        self.assertEqual([c["counts"]["joint"] for c in out["by_interval"]], [[2,1],[0,0]])
        self.assertNotIn("SYNTH_", json.dumps(out))

    def test_partitions(self):
        for opts in ({}, dict(erg_drop=100, v_drop=2, s_rise=2)):
            a = audit(SYNTH, "0,7,14", **opts)
            windows = [c["counts"] for c in a["by_interval"]]
            strata = list(a["by_visibility"].values())
            for key, (n, animals) in a["all"].items():
                self.assertEqual(n, sum(q[key][0] for q in windows))
                self.assertEqual(n, sum(q[key][0] for q in strata))
                self.assertLessEqual(animals, min(a["animals"], n))
            for item in [a["all"], *windows, *strata]:
                q = {k: v[0] for k,v in item.items()}
                self.assertEqual(q["scheduled"], q["paired"] + q["imaging_missing"]
                                 + q["ungradable"] + q["v_blank"])
                self.assertEqual(q["paired"], q["assessable"] + q["erg_missing"]
                                 + q["erg_poor"] + q["erg_zero"])
                self.assertEqual(q["both"], q["both_assessable"] + q["both_unknown"])
                self.assertEqual(q["joint_upper"], q["joint"] + q["both_unknown"])

    def test_input_order_and_lines(self):
        original = audit(SYNTH, "0,7,14")
        lines = SYNTH.splitlines()
        reverse = b"\r\n".join([lines[0]] + lines[:0:-1])
        for raw in (reverse, reverse + b"\r\n", reverse.replace(b"\r\n", b"\n")):
            self.assertEqual(audit(raw, "0,7,14"), original)

    def test_window_views_recover_margins(self):
        for drop in (1, 2, 4):
            report = audit(SYNTH, "0,7,14", v_drop=drop)
            windows = report["by_window_view"]
            keys = set(report["all"])
            self.assertEqual([(w["start"], w["end"]) for w in windows], [(0, 7), (7, 14)])
            self.assertNotIn("no_v_drop", keys)
            for w, margin in zip(windows, report["by_interval"]):
                groups = w["by_visibility"]
                self.assertEqual(set(groups), set(report["by_visibility"]))
                self.assertEqual(set(margin["counts"]), keys)
                for k in keys:
                    self.assertEqual(sum(c[k][0] for c in groups.values()), margin["counts"][k][0])
                for cell in groups.values():
                    self.assertEqual(set(cell), keys | {"no_v_drop", "s_rise_no_v_drop"})
                    self.assertEqual(cell["paired"][0], cell["v_drop"][0]+cell["no_v_drop"][0])
                    self.assertEqual(cell["s_rise"][0], cell["both"][0]+cell["s_rise_no_v_drop"][0])
            for name, margin in report["by_visibility"].items():
                self.assertEqual(set(margin), keys)
                for k in keys:
                    self.assertEqual(sum(w["by_visibility"][name][k][0] for w in windows), margin[k][0])

    def test_window_comparator_bilateral(self):
        # A contributes on opposite sides of the threshold. Both of B's eyes miss it.
        raw = data("A,L,0,3,0,clear,none,100,good", "A,R,0,3,0,clear,none,100,good",
                   "B,L,0,3,1,clear,none,100,good", "B,R,0,1,1,clear,none,100,good",
                   "C,L,0,,0,clear,none,100,good", "C,R,0,3,,ungradable,unknown,,missing",
                   "A,L,7,1,2,clear,none,80,good", "B,L,7,3,3,clear,none,70,good",
                   "A,R,7,2,2,clear,none,90,good", "B,R,7,2,2,clear,none,95,good",
                   "C,L,7,1,2,clear,none,80,good", "C,R,7,0,2,clear,none,10,good")
        cells = audit(raw, "0,7", v_drop=2, s_rise=2)["by_window_view"][0]["by_visibility"]
        for key, value in dict(scheduled=[5,3], paired=[4,2], v_blank=[1,1], both=[1,1],
                               v_drop=[1,1], no_v_drop=[3,2], s_rise_no_v_drop=[2,2],
                               s_rise=[3,2], joint=[1,1]).items():
            self.assertEqual(cells["clear"][key], value)
        self.assertEqual(cells["unavailable"]["ungradable"], [1, 1])
        for name in ("unavailable", "partial", "improved", "worsened"):
            self.assertEqual(cells[name]["no_v_drop"], [0, 0])
            self.assertEqual(cells[name]["s_rise_no_v_drop"], [0, 0])

    def test_clear_comparators_separated_by_time(self):
        windows = audit(SYNTH, "0,7,14")["by_window_view"]
        x, y = [w["by_visibility"]["clear"] for w in windows]
        self.assertEqual((x["paired"], x["v_drop"], x["both"]), ([2,2], [2,2], [1,1]))
        self.assertEqual((x["no_v_drop"], x["s_rise_no_v_drop"]), ([0,0], [0,0]))
        self.assertEqual((y["paired"], y["v_drop"], y["v_blank"]), ([2,2], [0,0], [1,1]))
        self.assertEqual((y["no_v_drop"], y["s_rise_no_v_drop"]), ([2,2], [1,1]))

    def test_missing_and_ungradable_are_not_bridged(self):
        absent = "Fake_1,L,3,,,missing,absent,,missing"
        lost = "Fake_1,L,3,4,,ungradable,whiteout,,missing"
        for mid, key in [(absent,"imaging_missing"), (lost,"ungradable")]:
            a = audit(data(FIRST, mid, LAST), "0,3,7")["all"]
            self.assertEqual(a[key], [2,1])
            self.assertEqual(a["paired"], [0,0])
            self.assertEqual(a["joint_upper"], [0,0])
        self.assertEqual(pair("Fake_1,L,0,,,missing,absent,80,good", lost.replace(",3,", ",7,"))[
                         "imaging_missing"], [1,1])

    def test_function_exclusions(self):
        zero = FIRST.replace(",100,", ",0,")
        lost = LAST.replace("80,good", ",missing")
        poor = LAST.replace("good", "poor")
        for x,y,k in ((zero, LAST, "erg_zero"), (zero, poor, "erg_poor"),
                      (zero.replace("good","poor"), lost, "erg_missing")):
            z = pair(x,y)
            self.assertEqual(z[k], [1,1])
            self.assertEqual(z["assessable"], [0,0])
            self.assertEqual(z["both_unknown"], [1,1])
            self.assertEqual(z["joint"], [0,0])
            self.assertEqual(z["joint_upper"], [1,1])
        self.assertEqual(audit(data(zero.replace("good","poor"), lost),
                               "0,7")["visits"]["erg_zero"], [1,1])

    def test_exact_arithmetic(self):
        for x,y,p,want in (
                ("0.000005","0.000004",20,1), ("0.000004","0.000004",1,0),
                ("99999999.999995","79999999.999996",20,1),
                ("99999999.999995","79999999.999997",20,0),
                ("99999999.999999","0.000001",100,0),
                ("99999999.999999","0",100,1), ("00000100","080.00",20,1)):
            q = pair(FIRST.replace("100",x), LAST.replace("80",y), erg_drop=p)
            self.assertEqual(q["joint"], [want,want])
        self.assertEqual(pair(v_drop=2)["both"], [0,0])
        self.assertEqual(pair(s_rise=2)["both"], [0,0])
        hi = pair(end=LAST.replace(",3,1,", ",0,4,"), v_drop=4, s_rise=4)
        self.assertEqual(hi["joint"], [1,1])

    def test_reject_tokens(self):
        bad = {0: ["", "-x", "+x", "=x", "@a", "A A", "_x", "a"*33],
               1: ["l", "LR", "M"], 2: ["01", "0.0", "-1", "1e3", "1000000"],
               3: ["5","-1","1.0","04"], 4: ["5","-1","","00"], 5: ["ungradable","Clear"],
               6: ["whiteout","unknown","absent"],
               7: ["", "NaN", "inf", "Infinity", "1e2", "1.0 ", "-1", "+1", "100000000",
                   "1.1234567", "1.", ".5", "9"*4500], 8: ["missing","Good","pass"]}
        for field, options in bad.items():
            for token in options:
                with self.subTest(field=field, token=token[:10]), self.assertRaises(Invalid):
                    fields = FIRST.split(",")
                    fields[field] = token
                    pair(",".join(fields))

    def test_reject_inconsistent_visibility(self):
        for fields in ("4,1,partial,none", "4,,partial,technical", "4,2,ungradable,unknown",
                       "4,,ungradable,none", "4,,missing,absent", ",,missing,technical",
                       ",,ungradable,absent", ",,ungradable,unrecorded"):
            with self.assertRaises(Invalid):
                pair(FIRST.replace("4,0,clear,none", fields))

    def test_reject_grid(self):
        good = data(FIRST, LAST)
        for raw in (data(FIRST, FIRST, LAST), data(FIRST), data(FIRST, LAST.replace(",L,",",R,")),
                    data(FIRST, LAST.replace("Fake_1","fake_1")), good.lower(), good + b"\n",
                    good.replace(b"clear", b'"clear"'), good + b"\r", b"\xef\xbb\xbf" + good,
                    good.replace(b"\n",b"\r"), data(), b"x"*5000001, good+b"\n"*50000):
            with self.assertRaises(Invalid):
                audit(raw, "0,7")
        for sched in ("", "0", "0,07", "0,7,7", "0,3,7", "0,8", "7,0", "0, 7",
                      "0,1000000", ",".join(map(str,range(129)))):
            with self.assertRaises(Invalid):
                audit(good, sched)
        for opt in (dict(v_drop=0), dict(s_rise=5), dict(erg_drop=101),
                    dict(erg_drop=0), dict(v_drop=True), dict(s_rise=1.0)):
            with self.assertRaises(Invalid):
                pair(**opt)

    def test_schedule_edges(self):
        rows = [FIRST.replace(",0,4,", f",{t},4,") for t in [*range(127),999999]]
        schedule = ",".join(map(str, [*range(127),999999]))
        self.assertEqual(audit(data(*rows), schedule)["all"]["scheduled"], [127,1])

    def test_cli(self):
        cmd = [sys.executable, "-B", str(HERE/"archive.py"), str(HERE/"synthetic.csv")]
        p = subprocess.run(cmd+["--schedule","0,7,14"], capture_output=True, check=True)
        self.assertEqual(json.loads(p.stdout), audit(SYNTH, "0,7,14"))
        for flags in ([], ["--schedule","0,14"], ["--schedule","0,7,14","--erg-drop","1.5"]):
            p = subprocess.run(cmd+flags, capture_output=True)
            self.assertEqual(p.returncode, 2)
            self.assertFalse(p.stdout)
            self.assertNotIn(b"SYNTH_", p.stderr)


if __name__ == "__main__":
    unittest.main()
