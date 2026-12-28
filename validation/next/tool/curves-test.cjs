"use strict";
// node curves-test.cjs [--pig PATH_TO_PIG_DIRECTORY]. No packages or network.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const solve = require("./curves.js");
assert.equal(solve, solve.feasibleLightRatio);
const ctx = vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(__dirname, "curves.js"), "utf8"), ctx);
assert.deepEqual(Object.keys(ctx), ["feasibleLightRatio"]);
const pig = process.argv[2] === "--pig" ? path.resolve(process.argv[3]) : path.join(__dirname, "..", "pig");

// These compact project tables contain only unquoted ASCII cells.
function csv(name) {
  const text = fs.readFileSync(path.join(pig, name), "utf8").trimEnd();
  assert.ok(!text.includes('"'));
  const [keys, ...lines] = text.split(/\r?\n/).map(line => line.split(","));
  return lines.map(fields => {
    assert.equal(fields.length, keys.length);
    return Object.fromEntries(keys.map((key, j) => [key, fields[j]]));
  });
}
const profiles = new Map();
for (const row of csv("printed.csv")) {
  if (row.adapt !== "DA" || row.eye !== "OD" || Number(row.step) < 3) continue;
  if (!profiles.has(row.animal)) profiles.set(row.animal, Array.from({length: 4}, () => []));
  const pair = profiles.get(row.animal)[Number(row.step)-3];
  const offset = {base: 0, later: 2}[row.visit];
  assert.ok(offset !== undefined && pair[offset] === undefined);
  pair[offset] = Number(row.a_uv);
  pair[offset+1] = Number(row.b_uv);
}
assert.equal(profiles.size, 12);
const expected = new Map();
for (const r of csv("smooth/ranges.csv")) {
  const key = [r.animal, r.pct, r.slope, r.gain].join("/");
  if (r.part === "0") {
    assert.ok(!expected.has(key) && !r.q_low && !r.q_high);
    expected.set(key, []);
  } else {
    const intervals = expected.get(key) || [];
    assert.equal(intervals.length + 1, Number(r.part));
    intervals.push([Number(r.q_low),Number(r.q_high)]);
    expected.set(key, intervals);
  }
}
assert.equal(expected.size, 660);
const caps = {fixed: 1, ten: 1.10, free: Infinity};
const passed = [0,0,0];
for (const name of profiles.keys()) {
  if (name === "B422") continue;
  const rows = profiles.get(name);
  for (const pct of [0,5,10,20]) for (const slope of [0.5,1,2,4,8]) {
    for (const [gain,cap] of Object.entries(caps)) {
      const key = [name,pct,slope,gain].join("/");
      const want = expected.get(key);
      assert.ok(want, key);
      const got = solve(rows, pct/100, slope, cap);
      assert.equal(got.length, want.length, key);
      for (let i=0; i<got.length; i++) {
        const [l,h] = got[i];
        assert.ok(1/3<=l && l<=h && h<=3 && (!i || got[i-1][1]<l), key);
        for (let j=0; j<2; j++) {
          assert.ok(Math.abs(got[i][j]-want[i][j]) <= 5.01e-10, key);
        }
      }
      passed[got.length]++;
    }
  }
}
assert.deepEqual(passed,[366,282,12]);

const b416 = profiles.get("B416");
const unchanged = intervals => intervals.some(([l,h]) => l<=1 && h>=1);
for (const slope of [0.5,1,2,4,8]) {
  for (const cap of [1,1.1,1.15,1.25,1.5,Infinity]) {
    const spans = solve(b416, .10, slope, cap);
    assert.equal(unchanged(spans), cap >= 1.15);
    // The plain browser script gets the same input via its sole global.
    assert.equal(JSON.stringify(spans),
                 JSON.stringify(ctx.feasibleLightRatio(b416,.10,slope,cap)));
  }
}
const synthetic = [1,3,10,30].map(x => [x,x,2*x,2*x]);
assert.deepEqual(solve(synthetic,0,1,1),[[2,2]]);
assert.deepEqual(solve(synthetic,0,.5,Infinity),[]);
assert.deepEqual(solve(synthetic,0,1,Infinity),[[1/3,3]]);
for (const size of [1 - Number.EPSILON,1 + Number.EPSILON]) {
  const close = [1,3,10,30].map(x => [x,x,x*size,x*size]);
  const narrow = solve(close,0,8,1);
  assert.equal(narrow.length,1);
  assert.equal(unchanged(narrow),false);
}
for (const cap of [1.1,1.15,1.25,1.5]) {
  const [[l,h]] = solve(synthetic,0,1,cap);
  assert.ok(Math.abs(l-2/cap)<1e-14 && Math.abs(h-2*cap)<1e-14);
}
for (const n of [Number.MIN_VALUE,Number.MAX_VALUE]) {
  const flat = Array.from({length:4}, () => [n,n,n,n]);
  assert.deepEqual(solve(flat,0,8,1), [[1/3,3]]);
}
for (const rows of [null,{},[],b416.slice(1),[...b416,b416[0]],Array(4),
                    [null,...b416.slice(1)],[[1,2,3],...b416.slice(1)]]) {
  assert.throws(() => solve(rows,.1,1,1));
}
for (const x of [NaN,Infinity,-Infinity,0,-1,"1",undefined,null,true]) {
  const invalid = b416.map(r => r.slice());
  invalid[2][3] = x;
  assert.throws(() => solve(invalid,.1,1,1));
}
for (const x of [NaN,Infinity,-.01,.201,"0.1",null,undefined]) assert.throws(() => solve(b416,x,1,1));
for (const x of [NaN,Infinity,0,3,"1",null,undefined]) assert.throws(() => solve(b416,.1,x,1));
for (const x of [NaN,-Infinity,0.9,1.14,"1",null,undefined]) assert.throws(() => solve(b416,.1,1,x));
console.log("PASS 660 feasible-set comparisons (366 empty, 282 single, 12 split), B416 gain challenge, ties, input limits and plain script.");
