"""Check both fictional files against Calibration and the arithmetic embedded in Waves."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def require(ok, text):
    if not ok:
        raise ValueError(text)


def profile(path, root, crossed):
    command = [sys.executable, "-B", "-S", str(root / "calibration/records/local.py"),
               str(path), "--offset-uv", "0", "--error-pct", "0", "--json"]
    report = json.loads(subprocess.check_output(command))
    counts = report["by_result"]
    require(report["fictional"] and report["steps"] == 2 and
            report["total"] == {"eyes": 4, "animals": 4, "comparisons": 4} and
            counts["gain_only"]["eyes"] == (2 if crossed else 4) and
            counts["incompatible"]["eyes"] == (2 if crossed else 0), "Unexpected Calibration fit")
    rows = {}
    with path.open(encoding="ascii", newline="") as f:
        for r in csv.DictReader(f):
            key = (r["animal"], int(r["visit"]), int(r["step"]))
            require(r["eye"] == "L" and r["accepted"] == "yes" and key not in rows, "Bad key")
            rows[key] = (int(r["a_uv"]), int(r["b_uv"]))
    return rows


def means(rows):
    return [[[sum(rows[f"DEMO_{group}{i}", visit, step][wave] for i in (1, 2)) / 2
              for visit, wave in product((0, 1), repeat=2)]
             for group in "AB"] for step in (1, 2)]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=HERE.parents[3], help="Full project root")
    root = cli.parse_args().root.resolve()
    folder = root / "validation/next"
    a = profile(HERE / "matched.csv", folder, False)
    b = profile(HERE / "crossed.csv", folder, True)
    gains = {"DEMO_A1": F(1), "DEMO_A2": F(1), "DEMO_B1": F(27, 25), "DEMO_B2": F(23, 25)}
    require(len(a) == len(b) == 16, "Wrong number of rows")
    for animal, step in product(gains, (1, 2)):
        g = gains[animal]
        require(F(10, 11) <= g <= F(11, 10), "Gain outside ceiling")
        require(tuple(x*g for x in a[animal, 0, step]) == a[animal, 1, step], "Not pure gain")
        other = {"DEMO_B1": "DEMO_B2", "DEMO_B2": "DEMO_B1"}.get(animal, animal)
        require(a[animal, 0, step] == b[animal, 0, step] and
                a[animal, 1, step] == b[other, 1, step], "Not a profile swap")
    cases = means(a)
    require(cases == means(b) == [[[200, 400, 200, 400], [200, 400, 192, 392]],
                                 [[250, 550, 250, 550], [250, 550, 242, 538]]], "Means differ")
    core = folder / "limits/core.js"
    require(core.read_text(encoding="utf-8").strip() in (root / "Waves.html").read_text(encoding="utf-8"),
            "The offline worksheet should contain the same arithmetic")
    js = """
const W=require(process.argv[1]);
console.log(JSON.stringify(JSON.parse(process.argv[2]).map(([r,v])=>[false,true].map(shared=>{
  const fit=W.solve(r,v,'1.10',shared);
  return fit===null?null:W.fraction(fit.U);
}))));
"""
    values = json.loads(subprocess.check_output(["node", "-e", js, str(core), json.dumps(cases)]))
    require(values == [["4", "4"], ["350/149", None]], "Unexpected Waves fits")
    for group, step in product("AB", (1, 2)):
        base = [a[f"DEMO_{group}{i}", 0, step] for i in (1, 2)]
        x = [u for u, v in base]
        y = [v-u for u, v in base]
        diff = [F(u, sum(x)) - F(p, sum(y)) for u, p in zip(x, y)]
        d = sum(map(abs, diff)) / 2
        spread = F(27-23, 25)
        observed = [gains[f"DEMO_{group}{i}"] for i in (1, 2)]
        def gap(gs):
            return abs(sum(c*g for c, g in zip(diff, gs)))
        require(max(gap(gs) for gs in product([F(23, 25), F(27, 25)], repeat=2)) == d*spread,
                "Bound not attained")
        if group == "B" and step == 1:
            require(d == F(1, 4) and gap(observed) == F(1, 25) == d*spread, "Wrong gain spread")
    print("PASS two fictional archives, four Waves results, eye gains and four sharp spread bounds")


if __name__ == "__main__":
    main()
