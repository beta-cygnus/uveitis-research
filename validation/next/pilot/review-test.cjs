"use strict";
// No browser or third-party packages. Run with node review-test.cjs [--python PATH].
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const assert = require("node:assert/strict");
const {spawnSync} = require("node:child_process");
const review = require("./review.js");
assert.equal(review.review, review);
const browser = {};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"review.js"),"utf8"), browser);
assert.deepEqual(Object.keys(browser), ["review"]);

let dir = __dirname;
let python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");
for (let i = 2; i < process.argv.length; i += 2) {
  if (!process.argv[i+1]) throw new Error("Expected a value for each option");
  if (process.argv[i] === "--python") python = process.argv[i+1];
  else if (process.argv[i] === "--pilot") dir = path.resolve(process.argv[i+1]);
  else throw new Error("Expected [--python PATH] [--pilot DIR]");
}
function oracle(args, input = "") {
  const run = spawnSync(python, ["-B", "-S", ...args], {
    cwd: dir, encoding: "utf8", input, maxBuffer: 8*1024*1024,
    env: {...process.env, PYTHONUTF8: "1", PYTHONOPTIMIZE: "", PYTHONSAFEPATH: "", PYTHONPATH: ""}
  });
  if (run.error) throw run.error;
  assert.equal(run.status, 0, run.stderr);
  return JSON.parse(run.stdout);
}

const raw = fs.readFileSync(path.join(dir, "synthetic.csv"), "utf8").replaceAll("\r\n","\n");
const lines = raw.trimEnd().split("\n");
const fields = lines[0].split(",");
function edit(text, index, edits) {
  const rows = text.split("\n"), values = rows[index].split(",");
  for (const [name, value] of Object.entries(edits)) {
    const i = fields.indexOf(name);
    assert(i !== -1);
    values[i] = value;
  }
  rows[index] = values.join(",");
  return rows.join("\n");
}
function redated(start, end) {
  return [lines[0], ...lines.slice(1).map(line => {
    const values = line.split(",");
    values[3] = values[3] === "14" ? start : end;
    return values.join(",");
  })].join("\n");
}
const confirmed = lines.slice(0,5).join("\n");
const one = edit(confirmed, 4, {prior:"unknown"});
const missing = {image:"", region:"", masked:"", hyaloid:"", view_a:"", call_a:"", view_b:"", call_b:""};
const cases = [];
function add(text, early = 14, late = 21) { cases.push([text,early,late]); }
add(raw);
add([lines[0], ...lines.slice(1).reverse()].join("\r\n") + "\r\n");
add(redated(21,35), 21,35);
add(redated(0,999999), 0,999999);
add(raw.replaceAll("FAKE1", "constructor").replaceAll("FAKE2", "toString"));
for (const prior of ["missed","noted","unknown","limited","pending","", "UNLISTED"]) {
  add(edit(one, 4, {prior}));
}
const variants = [
  {region:""}, {region:"SECOND"}, {masked:"unknown"}, {masked:"no"},
  {view_a:"inadequate",call_a:""}, {view_b:"unread",call_b:""},
  {call_a:"uncertain"}, {call_b:"uncertain"}, {call_a:"absent",call_b:"visible"},
  {hyaloid:"yes"}, {hyaloid:"unknown"}, {region:"", masked:"no",call_b:"uncertain"},
  {view_a:"unread",call_a:"",view_b:"inadequate",call_b:""}, missing
];
for (const slot of [1,2,3,4]) {
  for (const variant of variants) {
    add(edit(one, slot, variant));
    add(edit(confirmed, slot, variant));
  }
}
for (const variant of variants) {
  add(edit(edit(one,1,variant),2,{view_b:"inadequate",call_b:""}));
}
add(edit(edit(one,1,{call_a:"absent",call_b:"absent"}),2,{call_a:"visible",call_b:"visible"}));
add(edit(edit(one,1,{hyaloid:"unknown"}),4,{hyaloid:"yes"}));
add(edit(raw,7,{region:"REGION"}));
for (const changes of [
  {study:"OTHER"}, {animal:"OTHER"}, {animal:"_START"}, {eye:"OS"}, {eye:"R"},
  {day:"14"}, {day:"021"}, {day:"21 "}, {line:"V"}, {line:"v"}, {prior:"noted"},
  {image:"EX01"}, {image:""}, {image:"A/B"}, {image:"A".repeat(40)}, {image:"A".repeat(41)},
  {view_b:"unread"}, {view_a:"inadequate"}, {call_b:""}, {call_a:"0"},
  {hyaloid:""}, {masked:"true"}, {region:'"DISC"'}, {region:"DISC\r"}
]) add(edit(one, 2, changes));
for (const malformed of [
  "", lines[0], "\ufeff"+raw, raw+"\n\n", raw+",", raw+"\x00", raw.replaceAll("\n","\r"),
  lines.slice(0,-1).join("\n"), raw.trimEnd()+"\n"+lines[1], one.replace("DISC","DÍSC"),
  one.replace("DISC","SECRET_PRIVATE!"), one.replace("EX01","EX01,"), one.replace("EX01,","")
]) add(malformed);
for (const [x,y] of [[1,2],[21,14],[14,14],[14,1000000],[-1,21],[14.5,21]]) add(raw,x,y);

// Evaluate in one Python process. Only generated examples are supplied.
const expected = oracle(["-c", [
  "import json,sys,pilot",
  "def check(c):",
  "    csv,start,end=c",
  "    try: return pilot.audit(csv.encode('utf8'),f'{start},{end}')",
  "    except pilot.Invalid as exc: return str(exc)",
  "print(json.dumps([check(c) for c in json.load(sys.stdin)]))"
].join("\n")], JSON.stringify(cases));
const cliPilot = oracle(["pilot.py","synthetic.csv","--days","14,21","--json"]);
assert.deepEqual(cliPilot.review_context, {days:[14,21],fictional_marker_present:true});
delete cliPilot.review_context;
assert.deepEqual(expected[0], cliPilot);
assert.deepEqual(expected[0].prior_among_exceptions.missed, {eyes:1,mice:1});
assert.deepEqual(expected[0], expected[2]);
assert.equal(expected.length, cases.length);
const privateText = /FAKE|FICTION_ONLY|EX01|DISC|SECRET_PRIVATE/;
for (const engine of [review,browser.review]) {
  for (let i = 0; i < cases.length; i++) {
    let value;
    try { value = engine(...cases[i]); }
    catch (err) { value = err.message; }
    assert.doesNotMatch(JSON.stringify(value),privateText);
    assert.deepEqual(JSON.parse(JSON.stringify(value)),expected[i],"Case "+i);
  }
  for (const bad of [null,"14",NaN,Infinity,{},-0]) assert.throws(() => engine(one,bad,21));
  assert.throws(() => engine(null,14,21));
  assert.throws(() => engine("a".repeat(6000001),14,21), /too large/);
  assert.throws(() => engine(lines[0]+"\n"+"x\n".repeat(40001),14,21), /10000 eyes/);
}
const refused = expected.filter(item => typeof item === "string").length;
assert(refused > 0 && refused < cases.length);
console.log("PASS review, Node and plain browser script both match Python on",
            cases.length-refused, "reports and", refused, "rejections, including alternate days");
