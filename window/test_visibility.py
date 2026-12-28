"""Fictional crossed visibility checks. Run with python -B -S test_visibility.py."""
import unittest

import report


def classify(a="clear", b="clear", *, first="0", last="1", region="F", scan="B",
             present=True, eye="R", rise=1):
    scores, views = {}, {}
    for day, v, disc, grade, code, observed, area, view, vote in (
            ("0", "2", "2", first, "A", "A", "F", a, "0"),
            ("1", "1", "1", last, "B", scan, region, b, "1")):
        slot = ("fiction", eye, day)
        scores[slot] = dict(scan=code, vitreous=v, disc=disc, vessel="0", tissue="0", structure=grade)
        if day=="1" and not present:
            continue
        vote = "" if view=="lost" else vote
        views[slot] = dict(scan=observed, region=area, visibility=view,
                           reason="none" if view=="clear" else "media",
                           masked="yes", reader_a=vote, reader_b=vote)
    return report.classify(("fiction",eye), ["0","1"], dict(scores=scores,views=views,erg={}),
                           1,rise,20,"fictional")


def counts(block, group):
    return tuple(block[group+"_"+k] for k in ("pairs","structural_pairs","rises"))


YES, ZERO = [1,1], [0,0]


class TestVisibility(unittest.TestCase):
    def test_both_directions_and_disagreement_with_numeric_source(self):
        for impaired in ("lost","partial"):
            for a,b,name in ((impaired,"clear","impaired_to_clear"),
                             ("clear",impaired,"clear_to_impaired")):
                with self.subTest(a=a,b=b):
                    row = classify(a,b)
                    for key, direction in (("total","stable"), ("without_s","lower")):
                        block = report.by_sum([row],key)[direction]
                        self.assertEqual(counts(block,name), (YES,YES,YES))
                        self.assertEqual(counts(block,"clear"), (ZERO,ZERO,ZERO))
                        self.assertEqual(block["by_reader"]["not_comparable"], YES)
                        self.assertEqual(block["corroborated"], ZERO)
                    self.assertEqual(row["view_loss"], impaired=="lost")
                    self.assertIs(row["corroborated"], None)

    def test_source_missing_denominator(self):
        for grade in ("5",""):
            for state,name in (("clear","clear"), ("lost","impaired_to_clear")):
                with self.subTest(grade=grade,state=state):
                    row = classify(a=state, first=grade)
                    self.assertEqual(row["source_lost"], grade=="5")
                    for key, direction in (("total","unknown"), ("without_s","lower")):
                        block = report.by_sum([row],key)[direction]
                        self.assertEqual(counts(block,name), (YES,ZERO,ZERO))

    def test_lost_does_not_establish_field_match(self):
        for patch,state in ((dict(region=""),"lost"), (dict(region="G"),"lost"),
                            (dict(scan="ALT"),"mismatched_scan"), (dict(present=False),"missing")):
            with self.subTest(patch=patch):
                row = classify("lost", **patch)
                self.assertEqual(row["view"], state)
                self.assertTrue(row["view_loss"])
                block = report.by_sum([row],"total")["stable"]
                self.assertEqual(counts(block,"impaired_to_clear"), (ZERO,ZERO,ZERO))
        for a,b in (("lost","partial"), ("partial","lost"), ("lost","lost")):
            row = classify(a,b)
            self.assertIsNone(row["comparison_view"])

    def test_eyes_animals_and_threshold(self):
        both = [classify("partial", eye="L"),classify("lost", eye="R", first="1", last="1")]
        block = report.by_sum(both,"without_s")["lower"]
        self.assertEqual(counts(block,"impaired_to_clear"), ([2,1],[2,1],YES))
        block = report.by_sum([classify(rise=2)],"total")["stable"]
        self.assertEqual(counts(block,"clear"), (YES,YES,ZERO))


if __name__=="__main__":
    unittest.main()
