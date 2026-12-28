"use strict";
// node fit-test.cjs [--python PATH] [--calibration DIR]
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const path = require("node:path");
const {spawnSync} = require("node:child_process");
const fit = require("./fit.js");
assert.equal(fit,fit.recordingFit);
const browser = {};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"fit.js"),"utf8"),browser);
assert.deepEqual(Object.keys(browser),["recordingFit"]);

let python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");
let calibration = __dirname;
for (let i=2; i<process.argv.length; i+=2) {
  const value = process.argv[i+1];
  if (!value) throw new Error("Missing option value");
  if (process.argv[i]==="--python") python = value;
  else if (process.argv[i]==="--calibration") calibration = path.resolve(value);
  else throw new Error("Expected --python or --calibration");
}

// Include exact boundaries, reversed/zero differences, a singleton
// minimizing gain, a nontrivial minimizing interval and extreme amounts.
const cases = [
  [[["10","20","13","23"],["10","30","8","28"]],"0"],
  [[["20","10","35","15"]],"0"],
  [[["10","10","8","8"],["10","10","12","12"]],"0"],
  [[["9","9","11","11"],["11","11","9","9"]],"10"],
  [[["5","5","5","6"]],"0"], [[["5","6","5","5"]],"0"],
  [[["5","6","6","5"]],"0"], [[["5","6","5","6"],["5","6","5","7"]],"0"],
  [[["0.000001","999999.999999","0.000002","999999.999998"]],"0.000001"],
  [[["999999","0.000001","0.000001","999999"]],"50.000000"],
  [Array(16).fill(["1","1","2","2"]),"50"]
];
let seed = 941;
function next(n) {
  seed = (Math.imul(seed,1664525)+1013904223) >>> 0;
  return seed % n;
}
for (let test=0; test<160; test++) {
  const random = () => (1+next(500))+"."+String(next(1000000)).padStart(6,"0");
  const steps = Array.from({length:1+next(9)}, () => {
    if (test%2) return [random(),random(),random(),random()];
    const x=next(250)+1, y=next(250)+1, u=next(100);
    return [x,y,2*x+u,2*y+u].map(String);
  });
  cases.push([steps, (next(50000000)/1000000).toFixed(6)]);
}

// Compare every nonempty subset of printed steps 3–6 with exact Python.
// Full-profile results at 0, 5, 10 and 20% also have a saved CSV reference.
const oracle = String.raw`
import csv,json,sys
from itertools import combinations
from observed import PIG,profiles,fit
cases=json.load(sys.stdin)
def expected(steps,pct):
    answer=fit(steps,pct)
    if answer is None:
        return None
    return {k:str(getattr(answer,k)) for k in ("minimum_uv","at_low","at_high")}
real=[]
with open("results.csv",encoding="ascii") as f:
    saved={(r["animal"],r["pct"]):r for r in csv.DictReader(f) if r["reference"]=="printed"}
for eye,group in profiles(PIG).items():
    if len(group["printed"])!=4 or any((x*100).denominator!=1 for row in group["printed"] for x in row):
        raise ValueError("Expected four printed steps at hundredth precision")
    rows=[[f"{int(100*x)//100}.{int(100*x)%100:02d}" for x in row] for row in group["printed"]]
    for pct in ("0","5","10","20"):
        r=saved[eye,pct]
        want=None if r["feasible"]=="0" else dict(minimum_uv=r["min_u_uv"],at_low=r["g_at_min_lo"],at_high=r["g_at_min_hi"])
        if expected(rows,pct)!=want:
            raise ValueError("Printed profile mismatch")
    for size in range(1,5):
        for part in combinations(rows,size):
            real.extend([part,pct] for pct in ("0","5","10","20","30"))
print(json.dumps([real,[expected(*pair) for pair in real+cases]]))
`;
const call = spawnSync(python,["-B","-S","-c",oracle],{
  cwd:path.join(calibration,"observed"), input:JSON.stringify(cases), encoding:"utf8",
  env:{...process.env,PYTHONUTF8:"1",PYTHONPATH:"",PYTHONSAFEPATH:""}
});
if (call.error) throw call.error;
assert.equal(call.status,0,call.stderr);
const [real,expected] = JSON.parse(call.stdout);
assert.equal(real.length,825);
for (const p of ["0","5","10","20","30"]) {
  const data = real.filter(([,pct]) => pct === p);
  assert.deepEqual([1,2,3,4].map(n => data.filter(([rows]) => rows.length===n).length),
                   [44,66,44,11]);
}
assert.equal(expected.length,real.length+cases.length);
const valid = [["1","2","3","4"]];
for (const engine of [fit,browser.recordingFit]) {
  for (const [i,[rows,pct]] of [...real,...cases].entries()) {
    const result = engine(rows,pct);
    assert.deepEqual(JSON.parse(JSON.stringify(result)),expected[i],"profile "+i);
  }
  for (const x of ["","0","-1","1e3","2.",".5","03","1234567","0.0000001"," 2","3\n","4\r",2,null]) {
    assert.throws(() => engine([["1","2","2","1"],["3",x,"5","6"]],"0"));
  }
  for (const pct of ["-1","50.000001","",1,"1e1","０"]) assert.throws(() => engine(valid,pct));
  for (const bad of [null,[],[[]],Array(3),[Array(4)],Array(17).fill(valid[0])]) {
    assert.throws(() => engine(bad,"0"));
  }
}
console.log("PASS exact recording fits, Node and browser script,",real.length,
            "printed subsets and",cases.length,"generated cases, plus input checks");
