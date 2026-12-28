/* Synthetic checks for report.js. No files are supplied to the engine. */
"use strict";
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const api = require("./report.js");
const src = fs.readFileSync(require.resolve("./report.js"), "utf8");
assert(!/<\/script/i.test(src));
assert.deepEqual(Object.keys(api), ["report"]);

const days = ["7", "14"], endpoint = "SyntheticEndpoint";
const files = {
  roster: "study,animal,eye\nCanarySite,constructor,L\nCanarySite,constructor,R\n",
  scores: "study,animal,eye,day,scan,vitreous,disc,vessel,tissue,structure\n"+
          "CanarySite,constructor,L,7,S1,3,2,1,0,0\nCanarySite,constructor,L,14,S2,2,1,1,0,1\n"+
          "CanarySite,constructor,R,7,S3,0,1,1,0,4\nCanarySite,constructor,R,14,S4,0,1,1,0,5\n",
  views: "study,animal,eye,day,scan,region,visibility,reason,masked,reader_a,reader_b\n"+
         "CanarySite,constructor,L,7,S1,F,clear,none,yes,0,0\nCanarySite,constructor,L,14,S2,F,clear,none,yes,1,1\n"+
         "CanarySite,constructor,R,7,S3,F,partial,media,yes,0,0\nCanarySite,constructor,R,14,S4,F,lost,media,yes,,\n",
  erg: "study,animal,eye,day,trace,endpoint,amplitude_uv,quality\n"+
       "CanarySite,constructor,L,7,CanaryTrace,SyntheticEndpoint,99999999.999995,good\n"+
       "CanarySite,constructor,L,14,T2,SyntheticEndpoint,79999999.999996,good\n"
};
const read = patch => api.report({...files, ...patch}, days, endpoint);
const expected = read({});
assert.deepEqual(expected.fundus.stable.all_three, [1, 1]);
assert.deepEqual(expected.sensitivity.risk_difference, ["0", "1"]);
assert.equal(expected.sensitivity.omit_animal_unavailable, 1);
assert.equal(expected.sensitivity.omit_animal_envelope, null);
assert.deepEqual(expected.impaired_reasons.media, [1, 1]);
assert.deepEqual(expected.source_code_5, [1, 1]);
assert.deepEqual(expected.independent_view_loss, [1, 1]);
const canary = /Canary|SyntheticEndpoint|constructor|SECRET|99999999/;
assert.doesNotMatch(JSON.stringify(expected), canary);
assert.deepEqual(read({scores:files.scores.replaceAll("\n", "\r\n")}), expected);
const sandbox = {files, days, endpoint};
const browser = vm.runInNewContext(src+"\nJSON.stringify(WindowReport.report(files, days, endpoint))", sandbox);
assert.deepEqual(JSON.parse(browser), expected);
assert.deepEqual(Object.keys(sandbox), ["files", "days", "endpoint"]);

for (const [a, b, k] of [["99999999.999995", "79999999.999997", "no_drop"],
                        ["0.000005", "0.000004", "drop"], ["0.000005", "0.000005", "no_drop"],
                        ["0", "0", "zero_baseline"]]) {
  const erg = files.erg.replace("99999999.999995", a).replace("79999999.999996", b);
  assert.deepEqual(read({erg}).vitreous.fall.recordings[k], [1, 1]);
}
const {roster, scores} = files;
const subset = api.report({roster, scores}, days, endpoint);
assert.deepEqual(subset.source_rows, {scores:4, views:0, erg:0});
assert.deepEqual(subset.vitreous.fall.corroboration.unresolved, [1, 1]);
for (const [grades, flag] of [["0,", "no"], [",0", "no"], ["1,", "unresolved"],
                            [",1", "unresolved"], [",", "unresolved"]]) {
  const views = files.views.replace("S2,F,clear,none,yes,1,1", "S2,F,clear,none,yes,"+grades);
  const g = read({views}).vitreous.fall;
  assert.deepEqual(g.readers.incomplete, [1, 1]);
  assert.deepEqual(g.corroboration[flag], [1, 1]);
  assert.deepEqual(g.corroborated_and_erg_drop[flag], [1, 1]);
}
for (const later of ["F,clear,none,no", "F,partial,media,yes", "G,clear,none,yes"]) {
  const views = files.views.replace("S2,F,clear,none,yes,1,1", "S2,"+later+",0,");
  assert.deepEqual(read({views}).vitreous.fall.corroboration.unresolved, [1, 1]);
}
const partialPair = files.views.replace("S2,F,clear,none,yes,1,1", "S2,F,clear,none,yes,1,");
const enoughSource = files.scores.replace("S2,2,1,1,0,1", "S2,2,1,1,0,2");
assert.deepEqual(api.report({...files, scores:enoughSource, views:partialPair}, days, endpoint, 1, 2)
  .vitreous.fall.corroboration.no, [1, 1]);
assert.deepEqual(read({views:files.views.replace("S2,F", "S9,F")}).vitreous.fall.views.mismatched_scan, [1, 1]);
assert.deepEqual(read({erg:files.erg.replace("SyntheticEndpoint", "Other").replace("good", "poor")})
  .vitreous.fall.recordings.other_endpoint, [1, 1]);

function rejects(fn) {
  assert.throws(fn, e => e instanceof Error && !canary.test(e.message) && e.message.length < 120);
}
for (const patch of [
  {views:""}, {erg:null}, {erg:undefined}, {scores:"\ufeff"+scores}, {scores:scores+"\n"},
  {scores:scores.replace("S1","=SECRET")}, {scores:scores.replace("S1","S2")},
  {scores:scores.replace("S4","")}, {scores:scores.replace("S2,2","S2,5")},
  {views:files.views.replace("S2,F","S4,F")}, {views:files.views.replace("yes,,","yes,0,")},
  {erg:files.erg.replace("T2","CanaryTrace")}, {erg:files.erg.replace("79999999.999996","1e3")},
  {roster:roster.replace("\n","\r")}, {roster:roster.replace("Canary","Canary\0")},
  {roster:roster+"CanarySite,constructor,L\n"}, {scores:"a".repeat(6000001)},
  {scores:scores.split("\n")[0]+"\n".repeat(50002)}
]) rejects(() => read(patch));
for (const invalid of [["7", "07"], [7, 14], ["7","8\n"], ["14", "7"], ["7", "7"], ["7"]]) {
  rejects(() => api.report(files, invalid, endpoint));
}
for (const x of [true, null, "1", 0, 1.5, 5, NaN, Infinity]) {
  rejects(() => api.report(files, days, endpoint, x));
}
rejects(() => api.report(files, days, "SECRET\n"));
rejects(() => api.report(files, days, endpoint, 1, 1, 101));
rejects(() => api.report({get roster() {throw new Error("SECRET");}}, days, endpoint));
console.log("PASS Offline arithmetic, scope, privacy, data integrity and validation checks.");
