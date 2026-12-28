"use strict";
// Run with node spatial-test.cjs. No third-party libraries or image files.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const spatial = require("./spatial.js");
assert.equal(spatial.spatial, spatial);
const browser = {};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, "spatial.js"), "utf8"), browser);
assert.deepEqual(Object.keys(browser), ["spatial"]);
const args = process.argv.slice(2);
if (args.length && (args.length !== 2 || args[0] !== "--planes")) {
  throw new Error("Expected [--planes DIRECTORY]");
}
const dir = args[1] || path.join(__dirname, "../planes");
function read(file) {
  const text = fs.readFileSync(path.join(dir, file), "utf8").trim();
  assert(!text.includes('"')); // Both published tables use only unquoted fields.
  const [keys, ...rows] = text.split(/\r?\n/).map(line => line.split(","));
  return rows.map(row => {
    assert.equal(row.length, keys.length);
    return Object.freeze(Object.fromEntries(keys.map((key, i) => [key, row[i]])));
  });
}
const data = Object.freeze(read("counts.csv"));
const results = read("results.csv");
const layouts = {136:[135,136,137], 256:[255,256,257], 376:[375,376,377], spread:[136,256,376]};
const ref = [56,76,96,116,156,176,196,216,236,276,296,316,336,356,396,416,436,456];
const sum = xs => xs.reduce((s, x) => s+x, 0);
const minus = (xs, i) => sum(xs.filter((x,j) => j !== i));
const perm = [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];
const tested = [];
for (const a of data.filter(r => r.day === "0")) {
  const id = a.mouse + a.eye;
  const day = id.startsWith("TX12-") ? 6 : 7;
  const b = data.find(r => r.mouse === a.mouse && r.eye === a.eye && +r.day === day);
  const bad = new Set((a.flagged+" "+b.flagged).split(" ").filter(Boolean).map(Number));
  for (const [layout, indices] of Object.entries(layouts)) {
    const mode = layout === "spread" ? "spaced" : layout;
    const s = spatial(data, id, mode);
    assert.deepEqual(s, JSON.parse(JSON.stringify(browser.spatial([...data].reverse(), id, mode))));
    const before = indices.map(i => +a["n"+i]), after = indices.map(i => +b["n"+i]);
    const otherBefore = sum(ref.map(i => +a["n"+i])), otherAfter = sum(ref.map(i => +b["n"+i]));
    const flagged = [...bad].filter(i => ref.includes(i) || indices.includes(i)).length;
    const d = sum(after)-sum(before);
    const keeps = [0,1,2].every(i => d*(minus(after,i)-minus(before,i)) > 0);
    const opposite = d*(otherAfter-otherBefore) < 0;
    assert.deepEqual(s, {indices,before,after,otherBefore,otherAfter,day,flagged,keeps,opposite});
    tested.push({a,b,bad,layout,s});
  }
}
assert.equal(data.length,52);
assert.equal(tested.length,104);
assert.deepEqual(spatial(data, "TX13-A2L", "256"), {
  indices:[255,256,257], before:[0,1,0], after:[6,8,7],
  otherBefore:30, otherAfter:11, day:7, flagged:0, keeps:true, opposite:true
});

// Reconstruct all published totals. Only the trace sensitivity drops flagged pairs.
const summaries = new Set();
for (const row of results) {
  const {panel,scope,layout,direction,...fields} = row;
  const key = [panel,scope,layout,direction].join("/");
  summaries.add(key);
  const actual = Object.fromEntries(Object.keys(fields).map(k => [k,0]));
  const rise = direction === "rise";
  for (const {a,b,bad,layout:l,s} of tested) {
    if (a.panel !== panel || l !== layout) continue;
    if (!["all","trace",a.mouse.slice(0,4)].includes(scope)) continue;
    let delta = s.otherAfter-s.otherBefore;
    if (scope === "trace") {
      const clear = ref.filter(i => !bad.has(i));
      if (s.indices.some(i => bad.has(i)) || clear.length < 9) continue;
      delta = sum(clear.map(i => b["n"+i]-a["n"+i]));
    }
    actual.eligible++;
    actual.reference_target += (rise ? delta : -delta) > 0;
    const [x,y] = rise ? [s.before,s.after] : [s.after,s.before];
    actual.trio_tie += sum(y) === sum(x);
    if (sum(y) <= sum(x)) continue;
    const flag = delta === 0 ? "tie" : (scope === "trace" ? rise === (delta < 0) : s.opposite)
      ? "opposite" : "same";
    const passes = perm.map(p => p.every((j,i) => minus(y,j) > minus(x,i)));
    actual.assignment_sensitive += passes.includes(true) && passes.includes(false);
    actual["sum_"+flag]++;
    actual["max_"+flag] += y.every((_,i) => minus(y,i) > sum(x));
    actual["any_"+flag] += passes.every(Boolean);
    actual["paired_"+flag] += s.keeps;
    actual["vote_"+flag] += y.filter((v,i) => v > x[i]).length >= 2;
  }
  assert.deepEqual(actual, Object.fromEntries(Object.entries(fields).map(([k,v]) => [k,+v])),key);
}
assert.equal(results.length,64);
assert.equal(summaries.size,64);
const sample = data.filter(r => r.mouse + r.eye === "TX13-A2L");
const call = rows => spatial(rows, "TX13-A2L", "256");
assert.throws(() => spatial(data, "TX13-A2L", "spread"));
assert.throws(() => call([]));
assert.throws(() => call(sample.concat(sample)));
assert.throws(() => call([sample[0], sample[0]]));
for (const change of [{n255:""}, {n56:"-1"}, {flagged:"17"}, {day:"6"}]) {
  assert.throws(() => call([sample[0], {...sample[1], ...change}]));
}
const changed = call([{...sample[0],flagged:"56 135 255"},
                      {...sample[1],flagged:"56 256 376",n255:"1",n256:"1",n257:"0"}]);
assert.equal(changed.flagged,3);
assert.equal(changed.keeps,false); // Dropping 255 leaves a tie.
assert.equal(changed.opposite,true);
console.log("PASS spatial, 26 eyes × 4 layouts, 64 summaries, matched deletion and flag controls");
