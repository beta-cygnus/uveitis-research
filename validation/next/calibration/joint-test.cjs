"use strict";
// node joint-test.cjs [--python PATH] [--calibration DIR]
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const {spawnSync} = require("node:child_process");
const fit = require("./joint.js");
assert.equal(fit,fit.recordingJoint);
const source = fs.readFileSync(path.join(__dirname,"joint.js"),"utf8");
const browser = {};
vm.runInNewContext(source,browser);
assert.deepEqual(Object.keys(browser),["recordingJoint"]);
let python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");
let calibration = __dirname;
for (let i=2; i<process.argv.length; i+=2) {
  const value = process.argv[i+1];
  if (!value) throw new Error("Missing option value");
  if (process.argv[i] === "--python") python = value;
  else if (process.argv[i] === "--calibration") calibration = path.resolve(value);
  else throw new Error("Expected --python or --calibration");
}
const cases = [];
function add(data,u,e,want) {
  const [base,...later] = data.map(v => v.map(step => step.map(String)));
  cases.push([base,later,String(u),String(e),want]);
}
// Exact independent counterexamples from records/Guardrails.md and Free.md.
const opposite = [[100,102],[100,140],[140,100]].map(([a,b]) => [[a,b],[2*a,2*b]]);
add(opposite,20,"16.666666",false);
add(opposite,20,"16.666667",true);
const exact = [[[10,20],[30,20]],[[25,45],[55,35]],[[6,11],[14,9]],[[10,20],[30,20]]];
add(exact,5,0,true);
add(exact,"4.999999",0,false);
for (const scale of [2,16]) {
  const data = [[64,81,72],[72,64,81],[81,72,64]].map(v => v.map(a => [a,a*scale]));
  for (let i=0; i<3; i++) {
    const ordered = [data[i],data[(i+1)%3],data[(i+2)%3]];
    for (const visits of [ordered,[ordered[0],ordered[2],ordered[1]]]) {
      add(visits.slice(0,2),0,10,true);
      add(visits,"3.787974",10,false);
      add(visits,"3.787975",10,scale === 2);
      add(visits,999999,10,scale === 2);
    }
  }
}
add([[[3,3]],[[3,4]]],999999,0,false);
add([[[1,2]],[[2,1]]],999999,0,false);
add([[[9,11]],[[11,9]],[[4,4]]],999999,10,true);
add([[[9,11]],[[11,9]],[[4,4]]],999999,"9.999999",false);
add([[["0.000001","0.000002"]],[["499999.999999","999999.999998"]]],0,0,true);
add([[["999999.999999","0.000001"]],[["999999.999999","0.000001"]]],0,"50.000000",true);
add([[[1,2],[2,4]],[["1.33","2.67"],["2.67","5.33"]]],0,"0.25",true);
add([[[1,2],[2,4]],[["1.33","2.67"],["2.67","5.33"]]],0,0,false);

let seed = 95306;
function rand(n) {
  seed = (Math.imul(seed,1664525)+1013904223) >>> 0;
  return Math.floor(n*seed / 0x100000000);
}
const decimal = n => Math.floor(n/1e6)+"."+String(n%1e6).padStart(6,"0");
for (let i=0; i<180; i++) {
  const n = i%23 === 0 ? 16 : 1+rand(5);
  const v = 1+i%3;
  if (i%2 === 0) {
    // Known positive, signed step-specific offsets. Perturb reported values
    // independently up to the exact ends of the relative-error interval.
    const pct = [0,5,10,25,50][rand(5)];
    const base = Array.from({length:n}, () => [30+rand(500),30+rand(500)]);
    const read = x => decimal(x*(100+(rand(3)-1)*pct)*10000);
    const visits = Array.from({length:v},(_,j) => base.map(step => {
      const u = rand(21)-10;
      return step.map(x => read((j+1)*x+u));
    }));
    add([base.map(step=>step.map(read)),...visits],10,pct,true);
  } else {
    const value = () => decimal(1+rand(999999999998));
    add(Array.from({length:v+1}, () => Array.from({length:n},() => [value(),value()])),
        decimal(rand(900000000000)), decimal(rand(50000001)));
  }
}

// Use Python as parity oracle. A one-visit result also has to match the
// separate observed.fit solution on all 11 published four-step controls.
const oracle = String.raw`
import json,sys
from fractions import Fraction as Q
from joint import feasible
from observed import fit,profiles,PIG
def convert(visit):
    return [tuple(map(Q,pair)) for pair in visit]
def result(x):
    a,b,u,e,want=x
    ok=feasible(convert(a),list(map(convert,b)),Q(u),Q(e))
    if want is not None and ok != want:
        raise ValueError("Analytic check failed")
    return ok
generated=json.load(sys.stdin)
controls=[]
def text(x):
    if (100*x).denominator!=1:
        raise ValueError("Expected printed hundredths")
    return f"{int(100*x)//100}.{int(100*x)%100:02d}"
for profile in profiles(PIG).values():
    rows=profile["printed"]
    before=[[text(x),text(y)] for x,y,_,_ in rows]
    after=[[text(x),text(y)] for _,_,x,y in rows]
    for pct in [0,5,10,20,30]:
        paired=fit(rows,pct)
        for u in [0,20,200]:
            want=paired is not None and paired.minimum_uv<=u
            controls.append([before,[after],str(u),str(pct),want])
print(json.dumps([controls,[result(x) for x in generated+controls]]))
`;
const oracleRun = spawnSync(python,["-B","-S","-c",oracle],{
  cwd:path.join(calibration,"records"), input:JSON.stringify(cases), encoding:"utf8",
  env:{...process.env,PYTHONUTF8:"1",PYTHONPATH:"",PYTHONSAFEPATH:""}
});
if (oracleRun.error) throw oracleRun.error;
assert.equal(oracleRun.status,0,oracleRun.stderr);
const [controls,expected] = JSON.parse(oracleRun.stdout);
assert.equal(controls.length,165);
const all = cases.concat(controls);
assert.equal(expected.length,all.length);
const original = JSON.stringify(all);
for (const engine of [fit,browser.recordingJoint]) {
  for (const [i,[base,later,u,p]] of all.entries()) {
    assert.equal(engine(base,later,u,p),expected[i],"joint case "+i);
  }
  assert.equal(original,JSON.stringify(all));
  const row = [["1","2"]], bad = e => e.name === "RangeError";
  assert.equal(engine(row,[row],0,0),true);
  for (const x of ["","0","0.0","01","+1","-1","2.",".1","1e3","1\n"," 1","0.0000001","1234567","１",null,1]) {
    assert.throws(() => engine(row,[[[x,"1"]]],"1","10"),bad);
  }
  for (const u of ["1e3","-1","",null,0.5,"000","10.0000001"])
    assert.throws(() => engine(row,[row],u,"0"),bad);
  for (const p of ["-1","50.000001","51",NaN,".5",null])
    assert.throws(() => engine(row,[row],"10",p),bad);
  for (const later of [null,[],[row,row,row,row],Array(2),[[]],[[["1"]]],[[...row,...row]]])
    assert.throws(() => engine(row,later,"1","0"),bad);
  for (const base of [null,[],Array(1),Array(17).fill(row[0])])
    assert.throws(() => engine(base,[base],"1","0"),bad);
}
// Simulate an exhausted budget in memory, never alter the shipped file.
const stopped = {};
vm.runInNewContext(source.replace("pass<256","pass<0"),stopped);
assert.throws(() => stopped.recordingJoint(...cases[0].slice(0,4)), /No conclusion/);
console.log("PASS exact common baseline, Node and browser script,",cases.length,
            "invented cases,",controls.length,"recorded checks, invalid input and stop behavior");
