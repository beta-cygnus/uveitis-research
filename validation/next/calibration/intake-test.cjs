"use strict";
// Run node intake-test.cjs [--python PATH]. Only synthetic data.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const {spawnSync} = require("node:child_process");
const audit = require("./intake.js");
assert.equal(audit.recordingAudit,audit);
const browser = {};
for (const file of ["fit.js","intake.js"]) {
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,file),"utf8"),browser);
}
assert.deepEqual(Object.keys(browser).sort(),["recordingAudit","recordingFit"]);
let python = process.env.PYTHON || (process.platform==="win32" ? "python" : "python3");
let local = path.join(__dirname,"records"), observed = path.join(__dirname,"observed");
for (let i=2;i<process.argv.length;i+=2) {
  const arg = process.argv[i+1];
  if (!arg) throw new Error("Missing option value");
  if (process.argv[i]==="--python") python = arg;
  else if (process.argv[i]==="--local") local = path.resolve(arg);
  else if (process.argv[i]==="--observed") observed = path.resolve(arg);
  else throw new Error("Use --python, --local or --observed");
}
const raw = fs.readFileSync(path.join(local,"fictional.csv"),"utf8").replaceAll("\r\n","\n");
const [header,...rows] = raw.trimEnd().split("\n");
const cases = [];
function add(text,offset="5",pct="0") { cases.push([text,offset,pct]); }
function small(a,b,c,d) {
  return [header,"EXAMPLE,L,0,1,"+a+","+b+",yes","EXAMPLE,L,1,1,"+c+","+d+",yes"].join("\n");
}
function make(n,k) {
  const out = [header];
  for (let i=0;i<n;i++) for (let v=0;v<2;v++) for (let s=1;s<=k;s++) {
    out.push("A"+i+",L,"+v+","+s+",1,2,yes");
  }
  return out.join("\n");
}

add(raw);
add([header,...rows.slice().reverse()].join("\r\n"), "5.000000",0);
add(raw.replaceAll("DEMO_B","DEMO_A"));
add(raw.replaceAll("DEMO_","EXAMPLE_").replaceAll(",L,1,",",L,9999,").replaceAll(",R,1,",",R,9999,"));
add(small(9,9,7,8),100,0);
add(small(9,9,7,7),0,0);
add(small(12,4,10,2),"2",0);
for (const bound of ["3.333333","3.333334"]) add(small(1,4,4,6),bound);
const tied = small(9,9,11,11)+"\nEXAMPLE,L,0,2,11,11,yes\nEXAMPLE,L,1,2,9,9,yes";
for (const pct of ["10","9.999999"]) add(tied,"0",pct);
add(make(64,16),0,50);
add(small("0.000001","999999.999999","0.000002",1),"999999.999999","50.000000");
for (const pct of ["0","0.000001","2.5","10","25","50"]) {
  for (const offset of ["0","0.5","6","70.000001"]) add(raw,offset,pct);
}
const valid = cases.length;
const example = small(1,2,3,4);
for (const text of ["",header,raw.trimEnd()+"\n\n",raw.replaceAll("\n","\r"),"\ufeff"+raw,
    raw.trimEnd()+"\n"+rows[0],raw.replace(",L,",",R,"),raw.replace("DEMO_","EXAMPLE_"),
    raw.replace(",0,1,",",0,3,"),raw.replaceAll(",0,",",3,"),rows.slice(1).join("\n"),
    [header,...rows.slice(1)].join("\n"),make(65,16),make(1,17),"x".repeat(200001)]) add(text);
for (const [key,replacements] of [
  ["animal",["Animal","animal,","animal "]],
  ["EXAMPLE",["=ABC","-AA",""," A","A\x00","Aa",'"A"',"A".repeat(25),"Á","PRIVATE CODE"]],
  [",L,",[",l,",",OD,",",M,"]],
  [",yes",[",no",",Yes",",yes,",",",",yes "]],
  [",0,1,",[",1,1,",",0,0,",",-1,1,",",00,1,",",10000,1,"]],
  [",3,4,",[",,4,",",0,4,",",3,-4,",",3,NaN,",",3,1000000,",",1e2,4,",",3,4.0000001,",",3,04,"]]
]) for (const value of replacements) add(example.replaceAll(key,value));
for (const [bound,pct] of [[-1,0],[0,"50.000001"],[0,"1e2"],["-0",9],[null,0],
    ["",""],[0.5,0],["1,2",0],[true,false],["1e3",0],["01",0],["0","10."]]) add(example,bound,pct);

// Use the same Python API as the CLI. Keep fixture content in process memory.
const code = [
  "import json,sys",
  "sys.path.insert(1,sys.argv[1])",
  "import local",
  "def expected(row):",
  "    try: return local.audit(*row)",
  "    except ValueError: return None",
  "print(json.dumps([expected(row) for row in json.load(sys.stdin)]))"
].join("\n");
const run = spawnSync(python,["-B","-S","-c",code,observed], {
  cwd:local,input:JSON.stringify(cases),encoding:"utf8",
  env:{...process.env,PYTHONUTF8:"1",PYTHONPATH:"",PYTHONSAFEPATH:""}
});
if (run.error) throw run.error;
assert.equal(run.status,0,run.stderr);
const answers = JSON.parse(run.stdout);
assert.equal(answers.length,cases.length);
assert.equal(answers.filter(Boolean).length,valid);
assert.deepEqual(answers[0].total,{comparisons:4,eyes:2,animals:2});
assert.deepEqual(answers[0],answers[1]);
assert.equal(answers[2].total.animals,1);
assert.equal(answers[4].max_finite_min_uv,null);
assert.equal(answers[5].max_finite_min_uv,"0");
assert.equal(answers[7].by_result.shift_exceeds.comparisons,1);
assert.equal(answers[8].by_result.shift_within.comparisons,1);
assert.equal(answers[9].by_result.gain_only.comparisons,1);
assert.equal(answers[10].by_result.shift_exceeds.comparisons,1);
for (const engine of [audit,browser.recordingAudit]) {
  for (let i=0;i<cases.length;i++) {
    const check = () => engine(...cases[i]);
    if (i >= valid) {
      assert.equal(answers[i],null);
      assert.throws(check,{message:"Check the CSV, offset bound and error allowance."});
    } else {
      const output = JSON.stringify(check());
      assert.doesNotMatch(output,/DEMO_|EXAMPLE|PRIVATE/);
      assert.deepEqual(JSON.parse(output),answers[i],"case "+i);
    }
  }
}
console.log("PASS Python vs Node and browser script,",valid,"fictional reports and",
            cases.length-valid,"rejections, including size and exact threshold checks");
