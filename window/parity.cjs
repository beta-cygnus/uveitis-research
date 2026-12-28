/* node window/parity.cjs [--large]. Local generated cases only. Set PYTHON if needed. */
"use strict";
const assert = require("node:assert/strict");
const {execFileSync} = require("node:child_process");
const {report} = require("./report.js");

const args = process.argv.slice(2);
assert(args.length === 0 || (args.length === 1 && args[0] === "--large"),
       "Usage: node window/parity.cjs [--large]");
const python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");
const reference = String.raw`
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from report import Problem, report
cases = json.loads(sys.stdin.buffer.read())
results = []
for files, days, endpoint, rules in cases:
    with tempfile.TemporaryDirectory() as temp:
        for name in ("roster", "scores", "views", "erg"):
            if name in files:
                (Path(temp)/(name+".csv")).write_bytes(files[name].encode("utf8"))
        try:
            results.append(report(temp, days, endpoint, *rules))
        except Problem as e:
            if "SYN" in str(e) or "PRIVATE" in str(e):
                raise RuntimeError("Unsanitized error")
            results.append(None)
print(json.dumps(results, separators=(",", ":")))
`;

const headers = {
  roster: "study,animal,eye",
  scores: "study,animal,eye,day,scan,vitreous,disc,vessel,tissue,structure",
  views: "study,animal,eye,day,scan,region,visibility,reason,masked,reader_a,reader_b",
  erg: "study,animal,eye,day,trace,endpoint,amplitude_uv,quality"
};
function synthetic(n) {
  const out = Object.fromEntries(Object.entries(headers).map(([name, h]) => [name, [h]]));
  for (let i = 0; i < n; ++i) {
    const key = "SYNTH,SYN"+Math.floor(i/2)+","+(i%2 ? "L" : "R");
    out.roster.push(key);
    const m = i%8;
    for (const d of [7,14]) {
      const last = d === 14, scan = "S"+i+"_"+d;
      const prefix = key+","+d+","+scan;
      const v = last && !(i%2) ? "1" : "2";
      out.scores.push(prefix+","+v+","+(last ? "1,0,0,1" : "2,0,0,0"));
      const values = last ? ["1,1","1,1","0,","1,","1,0","0,0","0,0","1,1"][m] : "0,0";
      out.views.push(prefix+",F,clear,none,yes,"+values);
      const amp = last ? (m === 7 ? "79999999.999997" : "79999999.999996") : "99999999.999995";
      out.erg.push(key+","+d+",T"+scan+",DARK_B,"+amp+",good");
    }
  }
  return Object.fromEntries(Object.entries(out).map(([k, v]) => [k, v.join("\n")+"\n"]));
}

let passed = 0, failedAsExpected = 0;
function compare(cases) {
  const input = JSON.stringify(cases.map(x => x.args));
  const expected = JSON.parse(execFileSync(python, ["-B", "-S", "-I", "-c", reference],
    {cwd:__dirname, input, encoding:"utf8", maxBuffer:8*1024*1024}));
  assert.equal(expected.length, cases.length);
  return cases.map(({args:[files, days, endpoint, rules], valid}, i) => {
    assert.equal(expected[i] !== null, valid, "Unexpected reference disposition in case "+i);
    const run = () => report(files, days, endpoint, ...rules);
    if (!valid) {
      assert.throws(run, e => e instanceof Error && !/SYN|PRIVATE/.test(e.message), "Case "+i);
      failedAsExpected++;
      return null;
    }
    const observed = run();
    assert.deepEqual(observed, expected[i], "Numeric mismatch in case "+i);
    assert.doesNotMatch(JSON.stringify(observed), /SYN|PRIVATE|DARK_B|ALT/);
    passed++;
    return observed;
  });
}
function entry(files, valid=true, rules=[], endpoint="DARK_B", days=["7","14"]) {
  return {args:[files, days, endpoint, rules], valid};
}
function rewrite(files, fn) {
  const data = {};
  for (const [k, raw] of Object.entries(files)) {
    const [h, ...rows] = raw.trimEnd().split("\n");
    data[k] = [h, ...fn(k, rows)].join("\r\n");
  }
  return data;
}
function replace(files, name, a, b) {
  const edited = files[name].replace(a,b);
  assert.notEqual(edited, files[name]);
  return {...files, [name]:edited};
}

function normal() {
  const f = synthetic(17);
  const cases = [
    entry(f), entry(rewrite(f, (_, r) => r.reverse())),
    entry({roster:f.roster, scores:f.scores}),
    entry({roster:f.roster, scores:f.scores, views:f.views}),
    entry({roster:f.roster, scores:f.scores, erg:f.erg}),
    entry({roster:f.roster, scores:headers.scores}),
    entry(synthetic(1)), entry(synthetic(2)), entry(synthetic(3)),
    entry(f, true, [1,1,20], "ALT"), entry(f, true, [4,4,100]),
    entry(f, true, [1,1,1]), entry(f, true, [2,1,50])
  ];
  for (const [k, from, to] of [
    ["scores","S0_7,2,2,0,0,0","S0_7,2,2,5,0,0"],
    ["scores","S0_7,2,2,0,0,0","S0_7,2,2,0,0,5"],
    ["scores","S0_7,2,2,0,0,0",",2,,,,"],
    ["scores","S0_7,2,2,0,0,0","S0_7,,2,0,0,0"],
    ["views","S0_7,F","DIFFERENT,F"], ["views","S0_7,F","S0_7,"],
    ["views","S0_7,F","S0_7,G"], ["views","clear,none,yes","clear,none,no"],
    ["views","clear,none,yes,0,0","lost,media,yes,,"],
    ["views","clear,none,yes","partial,detachment,unknown"],
    ["views","clear,none,yes,0,0","clear,none,yes,,1"],
    ["erg","99999999.999995","0.000000"], ["erg","good","poor"],
    ["erg","DARK_B,99999999.999995,good","ALT,1,poor"]
  ]) cases.push(entry(replace(f, k, from, to)));
  for (let j=0; j<10; ++j) {
    // Vary row order and endpoint completeness separately across the three sources.
    const data = rewrite(f, (k, r) => k === "roster" ? r :
      r.filter((_, i) => (i*7+j+k.length)%11 > j%4).reverse());
    cases.push(entry(data, true, [1+j%2, 1+j%3, 10*(j+1)]));
  }
  for (const k of Object.keys(headers)) {
    for (const text of ["", "\ufeff"+f[k], f[k]+"\n", f[k]+f[k].split("\n")[1]+"\n"]) {
      cases.push(entry({...f, [k]:text}, false));
    }
  }
  for (const [k, from, to] of [
    ["roster","SYN0","=PRIVATE"], ["roster","SYN0","SYN\0"], ["roster","SYN0,R","SYN0,M"],
    ["scores","SYN0","PRIVATE"], ["scores","S0_7","S0_14"], ["scores",",7,",",8,"],
    ["scores","S0_7,2","S0_7,5"], ["scores","S0_7",""],
    ["views","S0_7","S0_14"], ["views","yes,0,0","yes,0,5"],
    ["views","clear,none","lost,media"], ["views","clear,none","partial,none"],
    ["erg","TS0_7","TS0_14"], ["erg","99999999.999995","99999999.9999999"],
    ["erg","99999999.999995","NaN"], ["erg","99999999.999995","1e5"]
  ]) cases.push(entry(replace(f, k, from, to), false));
  cases.push(entry({roster:f.roster}, false), entry({scores:f.scores}, false));
  for (const thresholds of [[true,1,10], ["1",1,20], [1,2.5,10], [1,0,10], [1,1,101]])
    cases.push(entry(f, false, thresholds));
  cases.push(entry(f, false, [], "PRIVATE/"), entry(f, false, [], "DARK_B", ["14","7"]));
  const traced = {...f, erg:f.erg.trimEnd().split("\n").map((row,i)=>
    row+(i?",measured":",recordability")).join("\n")+"\n"};
  cases.push(entry(traced));
  for (const q of ["good","poor","unknown"]) {
    cases.push(entry(replace(traced,"erg","99999999.999995,good,measured",","+q+",nonrecordable")));
  }
  for (const q of ["poor","unknown"])
    cases.push(entry(replace(traced,"erg","99999999.999995,good,measured",","+q+",unavailable")));
  cases.push(entry(replace(f,"erg","good","unknown")));
  for (const bad of ["0,good,nonrecordable",",good,measured",",good,","0,good,absent",",unknown,NR",",good,unavailable","1,poor,unavailable"])
    cases.push(entry(replace(traced,"erg","99999999.999995,good,measured",bad), false));
  const out = compare(cases);
  assert.deepEqual(out[0], out[1]);
  assert.equal(out[6].sensitivity.risk_difference, null);
  assert.equal(out[7].sensitivity.omit_animal_envelope, null);
}

function large() {
  const full = synthetic(25000);
  const [result] = compare([entry(full)]);
  assert.deepEqual(result.roster, [25000,12500]);
  assert.deepEqual(result.source_rows, {scores:50000, views:50000, erg:50000});
  assert.deepEqual(result.vitreous.fall.readers.incomplete, [3125,3125]);
  assert.deepEqual(result.vitreous.fall.corroboration.no, [9375,9375]);
  assert.deepEqual(result.sensitivity.risk_difference, ["-1/2","-1/4"]);
  assert.deepEqual(result.sensitivity.omit_animal_envelope, ["-6250/12499","-3124/12499"]);
  // Add just one eligible eye. A 50,001st observation is a separate limit.
  const extra = {roster:full.roster+"SYNTH,SYN12500,R\n", scores:headers.scores};
  compare([entry(extra, false)]);
}
normal();
if (args.length) large();
console.log("PASS Window Python and JavaScript, "+passed+" complete report comparisons and "+
            failedAsExpected+" expected rejections"+(args.length ? " including 25,000/25,001 eyes." : "."));
