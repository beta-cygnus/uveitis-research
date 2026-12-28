"use strict";
// Offline integrated eye-level checks, using only synthetic examples.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const {spawnSync} = require("node:child_process");

let python = process.env.PYTHON || (process.platform==="win32" ? "python" : "python3");
let root = __dirname;
for (let i=2;i<process.argv.length;i+=2) {
  const value = process.argv[i+1];
  if (!value) throw new Error("Missing option value");
  if (process.argv[i]==="--python") python = value;
  else if (process.argv[i]==="--calibration") root = path.resolve(value);
  else throw new Error("Expected --python or --calibration");
}
const records = path.join(root,"records");
const script = {};
for (const file of ["fit.js","joint.js","intake.js"]) {
  vm.runInNewContext(fs.readFileSync(path.join(root,file),"utf8"),script);
}
const engines = [
  [require(path.join(root,"intake.js")),require(path.join(root,"joint.js"))],
  [script.recordingAudit,script.recordingJoint]
];

const fixture = name => fs.readFileSync(path.join(records,name+".csv"),"utf8");
const cases = [];
function add(text,u,e,expected) { cases.push({args:[text,u,e],expected}); }
const reversal = fixture("fictional_joint");
const cycle = fixture("fictional_cycle");
const basic = fixture("fictional");
add(reversal,20,10,[0,1,0]);
add(reversal,"20","16.666666",[0,1,0]);
add(reversal,"20","16.666667",[1,0,0]);
add(cycle,"10","10",[0,1,0]);
for (const text of [reversal,cycle,basic,basic.replaceAll("DEMO_B","DEMO_A")]) {
  for (const e of ["0","0.000001","5","10","20","50"]) add(text,"7.000000",e);
}

// Four eyes in two animals. The left and right eye can land in different groups.
// Use nonconsecutive visit and step labels, reversed CSV order and CRLF.
function mix(n) {
  const rows = [];
  const keys = ["DEMO_X,L","DEMO_X,R","DEMO_Y,L","DEMO_Y,R"];
  const profile = [
    [[100,102],[100,140],[140,100]],
    [[30,60],[60,30],[30,60]],
    [[10,20],[20,40],[10,20]],
    [[80,40],[80,40],[80,40]]
  ];
  for (let i=0;i<keys.length;i++) {
    for (let v=0;v<=n;v++) for (const s of [1,2]) {
      const [a,b] = profile[i][v] || profile[i][0];
      rows.push([keys[i],v===0?0:v*7,s===1?2:11,a*s,b*s,"yes"].join(","));
    }
  }
  return ["animal,eye,visit,step,a_uv,b_uv,accepted",...rows.reverse()].join("\r\n");
}
for (const n of [1,2,3]) {
  add(mix(n),"20","10",n===1?[3,0,1]:[2,1,1]);
  for (const u of ["0","0.000001","5","20"]) {
    for (const e of ["0","5","16.666666","16.666667","50"]) add(mix(n),u,e);
  }
}
const valid = cases.length;
for (const [n,u,e] of [[4,"0","0"],[4,20,10],[5,"0","50"],[7,100,5]]) {
  add(mix(n),u,e,null);
}

const code = [
  "import json,sys,joint",
  "def run(args):",
  "    try: return joint.audit(*args)",
  "    except ValueError as exc:",
  "        if 'At most three later visits' not in str(exc): raise",
  "        return None",
  "print(json.dumps([run(args) for args in json.load(sys.stdin)]))"
].join("\n");
const py = spawnSync(python,["-B","-S","-c",code], {
  cwd:records,input:JSON.stringify(cases.map(x=>x.args)),encoding:"utf8",
  env:{...process.env,PYTHONUTF8:"1",PYTHONPATH:"",PYTHONSAFEPATH:""}
});
if (py.error) throw py.error;
assert.equal(py.status,0,py.stderr);
const expected = JSON.parse(py.stdout);
assert.equal(expected.length,cases.length);
const labels = ["joint_fit","separate_only","separate_failure"];
for (const [audit,joint] of engines) {
  assert.equal(typeof joint,"function");
  for (const [i,{args,expected:manual}] of cases.entries()) {
    const ref = expected[i];
    const read = () => audit(...args,joint);
    if (i>=valid) {
      assert.equal(ref,null);
      assert.throws(read,{message:"Check the CSV, offset bound and error allowance."});
      continue;
    }
    const result = JSON.parse(JSON.stringify(read()));
    const counts = Object.fromEntries(labels.map(k=>[k,ref.by_result[k].eyes]));
    assert.deepEqual(result.combined,counts,"joint categories, case "+i);
    if (manual) assert.deepEqual(labels.map(k=>counts[k]),manual,"known counts, case "+i);
    for (const k of ["eyes","animals"]) assert.equal(result.total[k],ref.total[k]);
    for (const k of ["steps","later_visits","offset_uv","error_pct","fictional"]) {
      assert.equal(result[k],ref[k]);
    }
    assert.equal(Object.values(counts).reduce((a,b)=>a+b),result.total.eyes);
    assert.equal(result.total.comparisons,result.total.eyes*ref.later_visits);
    if (ref.later_visits===1 || ref.error_pct==="0") assert.equal(counts.separate_only,0);
    assert.doesNotMatch(JSON.stringify(result),/DEMO_/);
  }
}
console.log("PASS joint Python vs Node and classic script:",valid,
            "aggregate reports and",cases.length-valid,"over-limit visit rejections");
