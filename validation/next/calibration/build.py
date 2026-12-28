"""Assemble or compare the portable, offline recording study."""
from argparse import ArgumentParser
import csv
from fractions import Fraction
from json import dumps
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DEST = ROOT/"Calibration.html"
sys.path.insert(0,str(HERE/"observed"))
from observed import PIG, profiles
from solve import US, CS


def read(name):
    return (HERE/name).read_text(encoding="utf8")


def encode(x):
    return dumps(x,separators=(",",":"),allow_nan=False).replace("<",r"\u003c")


def input_results():
    # Match the equations in bridge/Inputs.md, using exact numbers for
    # the weak-input end and bisection of the brighter limit.
    F = Fraction
    G,L,U = F("1.1"), F("0.9"), F(84151,9900)
    a,b,x,y = zip(*profiles(PIG)["B416"]["printed"])
    D = ((y[1]/G-U)/G)/(b[0]/L)
    E = (y[1]/G-x[1]/L)/G
    low,high = F(0),F(1)
    for _ in range(70):
        r = (low+high)/2
        if a[2]/G*r*r+E*r <= b[2]/L:
            low = r
        else:
            high = r
    with (PIG/"smooth/ranges.csv").open(newline="",encoding="ascii") as f:
        old = {row["slope"]:[float(row["q_low"]),float(row["q_high"])]
               for row in csv.DictReader(f,strict=True) if
               (row["animal"],row["gain"],row["pct"])==("B416","ten","10")
               and row["slope"] in ("1","0.5")}
    result = {}
    for k,p in (("0.5",2),("1",1)):
        pair = [float(D**p/3),float(low**p*10/3)]
        assert pair[0]<old[k][0]<old[k][1]<1<pair[1]<3
        result[k] = [old[k],pair]
    with (HERE/"bridge/unchanged.csv").open(newline="",encoding="ascii") as f:
        cells = list(csv.DictReader(f,strict=True))
    assert len(cells)==1056
    def count(e,cap,u):
        values = [int(r["feasible"]) for r in cells
                  if (r["pct"],r["gain"],r["U"])==(str(e),cap,str(u))]
        assert len(values)==11 and set(values)<={0,1}
        return sum(values)
    table = {e:[[count(e,g,u) for u in (0,5,10,20,50,100)]
                for g in ("fixed","ten","fifteen","free")] for e in (0,5,10,20)}
    assert table[10][1]==[2,3,5,6,6,7]
    return result,table


def bundle():
    with (HERE/"grid.csv").open(encoding="ascii",newline="") as f:
        rows = list(csv.DictReader(f,strict=True))
    grid = {}
    for row in rows:
        key = "/".join(row[k] for k in ("series","pixels","sign","order","C"))
        result = [int(row[k]) if row[k] else None for k in ("visit_min_U","joint_min_U")]
        if row["reading"]=="1":
            assert key not in grid
            grid[key] = result
        else:
            assert row["reading"]=="2" and grid[key]==result
    assert len(rows)==448 and len(grid)==224
    animals = {}
    for name,ref in profiles(PIG).items():
        def dec(v):
            assert (v*100).denominator==1
            value = f"{float(v):.2f}"
            assert Fraction(value)==v
            return value
        animals[name] = [[dec(value) for value in row] for row in ref["printed"]]
    inputs,fixed = input_results()
    data = dict(inputs=inputs,fixed=fixed,grid=grid,cs=CS,us=US,recordings=animals,cycle=read("records/fictional_cycle.csv"),example=read("records/fictional.csv"))
    s = read("page.html")
    for name,value in (("data",encode(data)),("fit",read("fit.js")),("intake",read("intake.js")),("joint",read("joint.js")),
                        ("ui",read("ui.js")),("styles",read("styles.css"))):
        tag = "[["+name+"]]"
        assert s.count(tag)==1
        s = s.replace(tag,value)
    assert len(s)<180000 and "http:" not in s
    return s


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    s = bundle()
    if cli.parse_args().write:
        DEST.write_text(s,encoding="utf8",newline="\n")
    assert DEST.read_text(encoding="utf8")==s
    print("PASS offline file matches search grid, 11 paired eyes, fictional examples and three JS calculators")
