"""Local one-step falsification check on Shome M4 and M6 weeks 7 and 8."""
import csv
from argparse import ArgumentParser
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = ("stress,M4_pair_forced,M6_V_total_fall_forced,M6_corrected_R_rise_forced,"
          "M6_flat_with_matched_V_falls_possible,both_main_claims_can_fail").split(",")


def verify_source(base):
    # All alternatives for these four local trajectories must agree.
    with (base/"source"/"paths.csv").open(encoding="utf-8-sig",newline="") as f:
        rows = list(csv.DictReader(f))
    expected = {("A3a","M4"):(6,1),("A2d","M4"):(3,4),("A3b","M4"):(5,7),
                ("A3a","M6"):(3,2),("A3b","M6"):(3,5)}
    for key,want in expected.items():
        got = {(int(r["w7"]),int(r["w8"])) for r in rows if (r["panel"],r["mouse"])==key}
        if got!={want}:
            raise ValueError("Check the week-7/8 paths.")


def article(path):
    from hashlib import sha256
    from xml.etree import ElementTree
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!="74100107e7905e3d70823dbb5c3ffd5b33d0b310de198ee9bc8a600cc2464a6e":
        raise ValueError("Unexpected article XML.")
    root = ElementTree.fromstring(raw)
    text = lambda t: " ".join("".join(t.itertext()).split())
    sections = {s.get("id","").split("-")[0]:text(s) for s in root.findall(".//sec")}
    table, = [t for t in root.findall(".//table-wrap") if "Table 2" in text(t)]
    scale = [text(r.findall("td")[1]) for r in table.findall(".//tbody/tr")]
    if not (len(scale)==5 and all(key in row for key,row in zip(
            ("< 20","20–60","60–100","two to three","four or more"),scale))
            and "small aggregates" in scale[2] and "masked observer" in sections["sec2dot3"]
            and "maximum possible score of 8" in sections["sec2dot4dot3"]
            and "obstructing the view" in sections["sec3dot3"]):
        raise ValueError("Check the table or source locators.")
    print("PASS. XML, vitreous table and selected text anchors. Interpret manually.")


def pairs(x,y,limit=4):
    def split(t):
        return [(i,t-i) for i in range(limit+1) if 0<=t-i<=limit]
    return list(product(split(x),split(y)))


def alternatives(m,mode):
    early,late = (6,1) if m==4 else (3,2)
    if mode=="swap_V7":
        early = 9-early
    for original in pairs(early,late):
        yield original,original
        if mode in ("exact","swap_V7"):
            continue
        for time,side,delta in product((0,1),(0,1),(-1,1)):
            a = original[time][side]
            b = a+delta
            if not 0<=b<=4:
                continue
            interval = "up12" if (a,b)==(1,2) else "down21" if (a,b)==(2,1) else "other"
            if mode in ("one",interval):
                q = list(map(list,original))
                q[time][side] = b
                yield original,tuple(map(tuple,q))


def match(v,z):
    return any(v[0][i]>v[1][i] and z[0][i]<z[1][i] for i in (0,1))


def no_rise(v,r,cut=2):
    # Can both fully visible R grades avoid rising? All allowed offsets
    # at BOTH visits, with one category at most in an eligible eye.
    for i in (0,1):
        def candidates(t):
            a = r[t][i]
            return (a,a+1) if v[t][i]>=cut and a<4 else (a,)
        if not any(x>=y for x,y in product(candidates(0),candidates(1))):
            return False
    return True


def local(mode):
    lost_pair = lost_rise = lost_fall = flat_matched = False
    for raw,v in alternatives(4,mode):
        if raw[0]==(3,3):
            # A single fixed counterexample works for every such one-step edit.
            assert min(v[0])>=2 and all(a>b for a,b in zip(*v))
            assert no_rise(v,((1,2),(2,2)))
            assert no_rise(v,((2,3),(3,4)))
        for s in pairs(3,4,3):
            if not match(v,s):
                lost_pair = True
                if mode!="swap_V7":
                    i, = [i for i in (0,1) if s[1][i]>s[0][i]]
                    other = 1-i
                    assert (raw[0][i],raw[1][i])==(2,1)
                    assert v[0][i]==v[1][i] and (v[0][other],v[1][other])==(4,0)
        for r in pairs(5,7):
            if no_rise(v,r):
                assert all(b==a+1 for a,b in zip(*r))
                assert sorted(r[0])==[2,3] and match(v,r)
    for raw,v in alternatives(6,mode):
        falls = sum(v[0])>sum(v[1])
        lost_fall |= not falls
        for r in pairs(3,5):
            hide = no_rise(v,r)
            lost_rise |= hide
            if mode!="swap_V7":
                assert not no_rise(raw,r)  # unchanged gate
                assert not no_rise(v,r,3)
                assert hide == (v[0]==(2,2) and all(b==a+1 for a,b in zip(*r)))
                if hide:
                    assert sorted(raw[0])==[1,2]
                    assert falls and match(v,r)
            if hide and all(a>b for a,b in zip(*v)):
                flat_matched = True
                if mode!="swap_V7":
                    assert v[1]==(1,1)
    return lost_pair,lost_fall,lost_rise,flat_matched


def calculate():
    status = {}
    for mode in ("exact","other","down21","up12","one","swap_V7"):
        a,b,c,d = local(mode)
        status[mode] = (a,b,c,d)
        yield [mode,int(not a),int(not b),int(not c),int(d),int(a and c)]
    choices = [(status[m4][0],*status[m6][1:]) for m4,m6 in
               (("exact","exact"),("one","exact"),("exact","one"))]
    a,b,c,d = map(any,zip(*choices))
    both = any(x and y for x,_,y,_ in choices)
    yield ["one_total",int(not a),int(not b),int(not c),int(d),int(both)]


if __name__=="__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--base",type=Path,default=HERE.parent,help="Folder containing source/.")
    ap.add_argument("--article",type=Path,help="Optional local PMC10377264.1.xml.")
    args = ap.parse_args()
    verify_source(args.base)
    if args.article:
        article(args.article)
    with (HERE/"stress.csv").open(encoding="utf-8",newline="") as f:
        if list(csv.reader(f))!=[HEADER]+[list(map(str,v)) for v in calculate()]:
            raise SystemExit("Local sensitivity mismatch.")
    print("PASS. Panel anchors, all local splits, one-point changes and one identity stress.")
