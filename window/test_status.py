"""Invented one-eye archive checks. Run python -B -S test_status.py."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import report


# The same field is clear, masked readers agree, the total is stable and V falls.
BASE = {
    "roster": "study,animal,eye\nDemo,M,R\n",
    "scores": ("study,animal,eye,day,scan,vitreous,disc,vessel,tissue,structure\n"
               "Demo,M,R,7,A,2,2,1,1,1\nDemo,M,R,14,B,1,1,1,1,2\n"),
    "views": ("study,animal,eye,day,scan,region,visibility,reason,masked,reader_a,reader_b\n"
              "Demo,M,R,7,A,F,clear,none,yes,1,0\nDemo,M,R,14,B,F,clear,none,yes,2,1\n"),
}
HEADER = "study,animal,eye,day,trace,endpoint,amplitude_uv,quality"
START = "B,50,good,measured"
END = "B,40,good,measured"
NR = "B,,good,nonrecordable"
ONE, NONE = [1,1], [0,0]


def evaluate(first=START, last=END, *, legacy=False):
    # Input order is reversed deliberately. The result must use visit order.
    with TemporaryDirectory() as folder:
        rows = [HEADER if legacy else HEADER+",recordability"]
        for day, value in (("14",last), ("7",first)):
            if value is not None:
                rows.append(f"Demo,M,R,{day},T{day},{value}")
        for name, text in {**BASE, "erg":"\r\n".join(rows)+"\r\n"}.items():
            (Path(folder)/(name+".csv")).write_bytes(text.encode("ascii"))
        return report.report(folder, ["7","14"], "B")


class Status(unittest.TestCase):
    def assert_pair(self, result, expected):
        self.assertEqual(result["schema"], "one-window-v2")
        self.assertEqual(result["days"], [7,14])
        group = result["vitreous"]["fall"]
        joint = {"drop":"yes", "no_drop":"no"}.get(expected, "unresolved")
        for field in ("recordings", "recording_on_corroborated"):
            counts = group[field]
            self.assertEqual(counts[expected], ONE)
            self.assertEqual(sum(v[0] for v in counts.values()), 1)
        self.assertEqual(group["corroborated_and_erg_drop"],
                         {k: ONE if k==joint else NONE for k in ("yes","no","unresolved")})
        stable = result["fundus"]["stable"]
        self.assertEqual(stable["qualified_on_v"], NONE if joint=="unresolved" else ONE)
        self.assertEqual(stable["all_three"], ONE if joint=="yes" else NONE)

    def check_status(self, a, b, expected):
        result = evaluate(a,b)
        self.assert_pair(result, expected)
        self.assertEqual(result["source_rows"]["erg"], sum(x is not None for x in (a,b)))
        self.assertEqual(result["absent_rows"]["erg"], sum(x is None for x in (a,b)))
        self.assertEqual(len(result["trace_status"]), 2)
        for item, day in zip((a,b), result["trace_status"]):
            self.assertEqual(sum(sum(q.values()) for q in day.values()), int(item is not None))
            if item is not None:
                quality,state = item.split(",")[-2:]
                self.assertEqual(day[state][quality], 1)

    def test_original_header_and_threshold(self):
        old = evaluate("B,50,good","B,40,good",legacy=True)
        self.assertEqual(old, evaluate())
        self.assert_pair(old, "drop")
        self.check_status(START, "B,40.000001,good,measured", "no_drop")
        with self.assertRaises(report.Problem):
            evaluate("B,50,good","B,,good",legacy=True)

    def test_measured_zero_and_explicit_nonrecordable(self):
        zero = "B,0.000000,good,measured"
        for a,b,outcome in ((START,zero,"drop"), (zero,END,"zero_baseline"),
                            (START,NR,"nonrecordable"), (NR,END,"nonrecordable"),
                            (NR,NR,"nonrecordable"), (zero,NR,"nonrecordable")):
            with self.subTest(a=a,b=b):
                self.check_status(a,b,outcome)

    def test_quality_and_independent_visit_totals(self):
        for quality, outcome in (("unknown","quality_unknown"), ("poor","poor")):
            for tail in ("0,{q},measured", ",{q},nonrecordable"):
                x = "B,"+tail.format(q=quality)
                with self.subTest(x=x):
                    self.check_status(START,x,outcome)
                    self.check_status(x,END,outcome)
        self.check_status("B,,unknown,nonrecordable","B,,poor,nonrecordable","poor")

    def test_missing_and_other_endpoint(self):
        x = "Other,,poor,nonrecordable"
        self.check_status(None, x, "missing")
        self.check_status(x, END, "other_endpoint")
        self.check_status(START, "Other,10,good,measured", "other_endpoint")
        self.check_status(NR, None, "missing")
        self.check_status(None, None, "missing")

    def test_none_requires_no_recording_rows(self):
        with TemporaryDirectory() as folder:
            for name, text in BASE.items():
                (Path(folder)/(name+".csv")).write_bytes(text.encode("ascii"))
            path = Path(folder)/"erg.csv"
            def review():
                return report.report(folder, ["7","14"], "NONE")
            blank = review()
            self.assert_pair(blank, "missing")
            for header in (HEADER, HEADER+",recordability"):
                path.write_text(header+"\n", encoding="ascii")
                self.assertEqual(review(), blank)
            for text in (HEADER+"\nDemo,M,R,7,T7,NONE,50,good\nDemo,M,R,14,T14,NONE,40,good",
                         HEADER+"\nDemo,M,R,7,T7,B,50,good",
                         HEADER+",recordability\nDemo,M,R,7,T7,B,,unknown,unavailable"):
                path.write_text(text+"\n", encoding="ascii")
                with self.assertRaisesRegex(report.Problem, "NONE"):
                    review()

    def test_reject_inconsistent_status(self):
        for value in ("B,,good,measured", "B,,unknown,measured", "B,0,good,nonrecordable",
                      "B,5,poor,nonrecordable", "B,0,unknown,nonrecordable",
                      "B,5,good,", "B,,good,Nonrecordable", "B,0,good"):
            with self.subTest(value=value), self.assertRaises(report.Problem):
                evaluate(START,value)

    def test_unavailable_attempt(self):
        for quality, outcome in (("poor","poor"), ("unknown","quality_unknown")):
            x = f"B,,{quality},unavailable"
            with self.subTest(quality=quality):
                self.check_status(START,x,outcome)
                self.check_status(x,NR,outcome)
                self.check_status(x,None,"missing")
        for value in ("B,,good,unavailable", "B,0,poor,unavailable", "B,2,unknown,unavailable"):
            with self.subTest(value=value), self.assertRaises(report.Problem):
                evaluate(value,END)


if __name__ == "__main__":
    unittest.main()
