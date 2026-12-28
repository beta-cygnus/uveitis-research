"""Failure paths and mathematical checks using only fictional examples."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unittest

import report as r

HERE = Path(__file__).resolve().parent
DAYS = ["7","14"]
BASE = {k:(HERE/"fictional"/(k+".csv")).read_text(encoding="ascii") for k in r.SPEC}


def example(files, days=DAYS, endpoint="DARK_B", **kwargs):
    with TemporaryDirectory() as d:
        for name,text in files.items():
            if text is not None:
                (Path(d)/(name+".csv")).write_bytes(text.encode("utf8"))
        return r.report(d,days,endpoint,**kwargs)


def modify(table,line,**kwargs):
    rows = BASE[table].splitlines()
    keys, row = rows[0].split(","), rows[line].split(",")
    for k,v in kwargs.items():
        row[keys.index(k)] = v
    rows[line] = ",".join(row)
    return {**BASE,table:"\n".join(rows)+"\n"}


class Integrity(unittest.TestCase):
    def test_source_and_clear_rereads(self):
        result = example(BASE)
        self.assertEqual(result["roster"],[16,8])
        self.assertEqual(result["source_rows"],dict(scores=31,views=31,erg=29))
        self.assertEqual(result["source_code_5"],[1,1])
        self.assertEqual(result["independent_view_loss"],[1,1])
        first = result["fundus"]["stable"]
        for k,v in {"roster":[9,6],"recorded_rise":[8,6],"clear_pairs":[6,4],"clear_rises":[5,4],"corroborated":[4,3],
                    "also_v_fall":[3,3],"qualified_on_v":[1,1],"all_three":[1,1]}.items():
            self.assertEqual(first[k],v)
        self.assertEqual(result["without_structure"]["stable"]["roster"],[4,4])
        self.assertEqual(result["vitreous"]["fall"]["corroborated_and_erg_drop"],
                         dict(yes=[1,1],no=[3,3],unresolved=[5,4]))
        self.assertEqual(result["sensitivity"]["risk_difference"],["-2/9","11/18"])
        self.assertEqual(result["sensitivity"]["omit_animal_envelope"],["-17/40","3/4"])

    def test_distinct_mice_are_not_additive(self):
        x = example(BASE)["vitreous"]
        self.assertEqual({k:g["roster"] for k,g in x.items()},dict(fall=[9,7],other=[6,5],unknown=[1,1]))
        self.assertEqual(x["fall"]["views"]["partial_to_clear"],[1,1])
        self.assertEqual(x["fall"]["views"]["lost"],[1,1])
        self.assertEqual(x["other"]["views"]["unmatched_field"],[1,1])
        self.assertEqual(x["other"]["views"]["mismatched_scan"],[1,1])
        for g in x.values():
            for key in ("views","readers","recordings","recorded_rise","corroboration","corroborated_and_erg_drop"):
                self.assertEqual(sum(a[0] for a in g[key].values()),g["roster"][0])

    def test_no_optional_files(self):
        x=example({**BASE,"views":None,"erg":None})
        self.assertEqual(x["fundus"]["stable"]["recorded_rise"],[8,6])
        self.assertEqual(x["fundus"]["stable"]["corroborated"],[0,0])
        self.assertEqual(x["vitreous"]["fall"]["recordings"]["missing"],[9,7])

    def test_orders_and_line_endings(self):
        shuffle={}
        for k,s in BASE.items():
            rows=s.splitlines()
            shuffle[k]="\r\n".join([rows[0]]+list(reversed(rows[1:])))
        self.assertEqual(example(shuffle),example(BASE))

    def test_no_identifiers_or_local_inputs_in_result(self):
        doc=json.dumps(example(BASE))
        for key in ("DEMO","M1","S1R7","T1R7","central","ALT","DARK_B","7R14"):
            self.assertNotIn(key,doc)
        with self.assertRaises(r.Problem) as caught:
            example(modify("views",1,animal="PrivateLabel"))
        self.assertNotIn("PrivateLabel",str(caught.exception))

    def test_duplicate_or_wrong_key(self):
        for k,text in BASE.items():
            with self.subTest(k=k), self.assertRaises(r.Problem):
                example({**BASE,k:text+text.splitlines()[1]+"\n"})
        for k,overrides in [("roster",dict(eye="X")),("roster",dict(study="other")),
              ("erg",dict(day="8")),("erg",dict(animal="m1")),("erg",dict(trace="T1R14")),
              ("scores",dict(scan="S1R14")),("views",dict(scan="S1R14")),
              ("scores",dict(eye="OU")),("scores",dict(study="other"))]:
            with self.subTest(k=k,values=overrides), self.assertRaises(r.Problem):
                example(modify(k,1,**overrides))

    def test_missing_roster_and_header_errors(self):
        for k in BASE:
            for s in ("",BASE[k]+"\n",BASE[k].upper(),BASE[k].replace(",",";",1),
                      "\ufeff"+BASE[k],BASE[k]+"X,Y,Z,\r"):
                with self.subTest(k=k),self.assertRaises(r.Problem):
                    example({**BASE,k:s})
        with self.assertRaises(r.Problem):
            example(dict(BASE,roster=r.SPEC["roster"]+"\n"))

    def test_fields_not_interchangeable(self):
        for table,values in [("scores",dict(vitreous="5")),("scores",dict(vessel="-1")),
            ("scores",dict(structure="0.0")),("scores",dict(scan="")),("scores",dict(disc=" ")),
            ("views",dict(reader_a="5")),("views",dict(masked="1")),("views",dict(visibility="clear",reason="media")),
            ("views",dict(visibility="lost",reason="media")),("views",dict(visibility="unknown")),
            ("erg",dict(quality="fair")),("erg",dict(trace="")),("erg",dict(amplitude_uv="01")),
            ("erg",dict(amplitude_uv="1.0000000")),("erg",dict(amplitude_uv="-2")),
            ("erg",dict(amplitude_uv="1e3")),("erg",dict(amplitude_uv=""))]:
            with self.subTest(values=values),self.assertRaises(r.Problem):
                example(modify(table,1,**values))

    def test_rule_validation(self):
        for values in [dict(v_drop=True),dict(s_rise=5),dict(v_drop=0),dict(erg_drop=101),
                       dict(days=["7","7"]),dict(days=["7","0"]),dict(days=["07","14"]),
                       dict(days=["7","14","21"]),dict(endpoint="")]:
            with self.subTest(values=values),self.assertRaises(r.Problem):
                example(BASE,**values)

    def test_lost_s_does_not_remove_v(self):
        x=example(modify("scores",2,structure="5"))
        self.assertEqual(x["source_code_5"],[2,2])
        self.assertEqual(x["vitreous"]["fall"]["roster"],[9,7])
        self.assertEqual(x["fundus"]["stable"]["roster"],[8,6])
        self.assertEqual(x["vitreous"]["fall"]["recorded_rise"]["unresolved"],[2,2])

    def test_mask_or_field_change(self):
        for kw in [dict(masked="no"),dict(masked="unknown"),dict(region=""),
                dict(region="adjacent"),dict(scan="OTHER"),dict(reader_a=""),
                dict(visibility="partial",reason="media")]:
            z=example(modify("views",2,**kw))
            self.assertEqual(z["fundus"]["stable"]["corroborated"],[3,3])
            self.assertEqual(z["fundus"]["stable"]["all_three"],[0,0])

    def test_incomplete_reader_negative(self):
        for a,b in [("1",""),("","0")]:
            x=example(modify("views",2,reader_a=a,reader_b=b))["vitreous"]["fall"]
            self.assertEqual(x["readers"]["incomplete"],[1,1])
            self.assertEqual(x["corroboration"]["no"],[3,3])
            self.assertEqual(x["corroboration"]["unresolved"],[3,2])

    def test_exact_threshold(self):
        for v,hit in [("80",1),("80.000001",0),("79.999999",1),("0",1)]:
            x=example(modify("erg",2,amplitude_uv=v))
            self.assertEqual(x["fundus"]["stable"]["all_three"],[hit,hit])
        for kw in [dict(amplitude_uv="0"),dict(quality="poor"),dict(endpoint="OTHER")]:
            x=example(modify("erg",1,**kw))
            self.assertEqual(x["fundus"]["stable"]["all_three"],[0,0])
        self.assertEqual(example(BASE,s_rise=2)["fundus"]["stable"]["recorded_rise"],[0,0])

    def test_no_v_or_no_comparison(self):
        x=example(dict(BASE,scores=r.SPEC["scores"]))
        self.assertEqual(x["vitreous"]["unknown"]["roster"],[16,8])
        self.assertIsNone(x["sensitivity"]["risk_difference"])
        self.assertIsNone(x["sensitivity"]["omit_animal_envelope"])
        self.assertIsNone(example(BASE,v_drop=4)["sensitivity"]["risk_difference"])

    def test_full_unknown_or_negative(self):
        for trio in product((None,False,True),repeat=3):
            true_values={all(opts) for opts in product(*[(False,True) if x is None else (x,) for x in trio])}
            want=None if len(true_values)>1 else true_values.pop()
            self.assertIs(r.conjunction(*trio),want)

    def test_contrast_exhaustive(self):
        # Enumerate every missing binary review, plus all one-mouse omissions.
        def brute(rows):
            a=[z["corroborated"] for z in rows if z["v"]=="fall"]
            b=[z["corroborated"] for z in rows if z["v"]=="other"]
            if not a or not b:
                return []
            return [F(sum(y[:len(a)]),len(a))-F(sum(y[len(a):]),len(b))
                    for y in product(*[(0,1) if x is None else (int(x),) for x in a+b])]
        rand=random.Random(2812)
        for _ in range(160):
            rows=[dict(animal=i//2,v=rand.choice(r.GROUPS),corroborated=rand.choice((True,False,None)))
                  for i in range(rand.randint(1,10))]
            x = r.contrast(rows)
            leave=[brute([t for t in rows if t["animal"]!=a]) for a in {t["animal"] for t in rows}]
            self.assertEqual(x["omit_animal_unavailable"],leave.count([]))
            for key,out in [("risk_difference",brute(rows)),("omit_animal_envelope",sum(leave,[]))]:
                self.assertEqual(x[key],[str(min(out)),str(max(out))] if out else None)


if __name__=="__main__":
    unittest.main()
