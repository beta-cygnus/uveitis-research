"""Compare installed JavaScript with the oracle over fixed and seeded fictional cases."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
from random import Random
import subprocess

import oracle


def seeded():
    rand = Random(49019)
    for it in range(160):
        rows = []
        for g in ("R","V"):
            for ai in range(1+rand.randrange(2)):
                sides = "LR" if rand.randrange(2) else rand.choice("LR")
                for side in sides:
                    a,b = (rand.randint(1,18) for _ in range(2))
                    c = max(1,a+rand.randint(-4,4))
                    d = max(1,b+rand.randint(-4,4))
                    rows.append([g,g+str(ai),side,*map(str,(a,b,c,d))])
        G = rand.choice(["1.01","1.10","1.25","1.5","2"])
        U = rand.choice(["0","1","2","3","10"])
        yield dict(name=f"seed{it}",rows=rows,G=G,U=U)


def expected(case):
    rows,G,U = case["rows"], F(case["G"]), F(case["U"])
    arms = {}
    signed = []
    for g in ("R","V"):
        subset = [r for r in rows if r[0] == g]
        counts = Counter(r[1] for r in subset)
        means = [F(0)]*4
        values = []
        for r in subset:
            w = F(1,len(counts)*counts[r[1]])
            a,b,c,d = map(F,r[3:])
            terms = [w*v for v in (a,b,c,d)]
            means = [x+y for x,y in zip(means,terms)]
            values.append((w*c,w*(d-c)))
            signed.append((r,(1 if g=="V" else -1)*w*(d-c)))
        p = means[3]-means[2]
        nonnegative = min(v for u,v in values) >= 0
        distance = None
        if nonnegative and p>0:
            distance = str(sum(abs(u/means[2]-v/p) for u,v in values)/2)
        arms[g] = dict(n=len(counts),eyes=len(subset),means=list(map(str,means)),
                       D=distance,positive=nonnegative)
    def start_peak(g):
        a,b = map(F,arms[g]["means"][:2])
        return b-a
    target = start_peak("V")-start_peak("R")
    states = {}
    for mode in oracle.MODES:
        block = defaultdict(F)
        length = {"common":0,"group":1,"animal":2,"eye":3}[mode]
        for r,p in signed:
            block[tuple(r[:length])] += p
        endpoints = [sum(a*g for a,g in zip(block.values(),gains))
                     for gains in product([1/G,G], repeat=len(block))]
        ok = oracle.solve(rows,G,U,mode)
        if "expected" in case:
            oracle.require(case["expected"][mode]==ok,"Known fixture changed")
        if ok:
            states[mode] = "gain" if not U or oracle.solve(rows,G,0,mode) else "fits"
        elif not min(endpoints) <= target <= max(endpoints):
            states[mode] = "peak"
        else:
            states[mode] = "over"
    return dict(states=states,arms=arms)


JS = """
const p = require(process.argv[1]), w=require(process.argv[2]);
const cases = JSON.parse(require('fs').readFileSync(0,'utf8'));
const out = cases.map(({rows,G,U},index)=>{
  const sep = index%2?',':'\\t';
  const data = [p.header.split(','),...rows].map(s=>s.join(sep)).join(index%3?'\\n':'\\r\\n');
  const result = p.evaluate(p.read(data),G,U);
  for (const arm of Object.values(result.arms)) {
    arm.means=arm.means.map(w.fraction);
    if (arm.D!==null)arm.D=w.fraction(arm.D);
  }
  return result;
});
console.log(JSON.stringify(out));
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[4])
    args = parser.parse_args()
    path = args.root.resolve()/"validation/next/limits"
    cases = json.loads((oracle.HERE/"cases.json").read_text(encoding="ascii")) + list(seeded())
    results = json.loads(subprocess.check_output(
        ["node","-e",JS,str(path/"profiles.js"),str(path/"core.js")],
        input=json.dumps(cases),text=True))
    oracle.require(len(results)==len(cases),"Missing result")
    counts = Counter()
    for item,actual in zip(cases,results):
        wanted = expected(item)
        if actual != wanted:
            raise ValueError((item,wanted,actual))
        counts.update(actual["states"].values())
    print(f"PASS {len(cases)} profiles and {4*len(cases)} states, arm counts, means and later distances")
    print(dict(counts))


if __name__ == "__main__":
    main()
