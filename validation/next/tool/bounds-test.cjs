"use strict";
// node bounds-test.cjs [path/to/omissions.csv]. No packages or network.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const run = require("./bounds.js");
assert.equal(run, run.omission);
const ctx = vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(__dirname, "bounds.js"), "utf8"), ctx);
assert.deepEqual(Object.keys(ctx), ["omission"]);
const input = process.argv[2] || path.join(__dirname, "..", "selection", "omissions.csv");
const lines = fs.readFileSync(input, "utf8").replace(/^\uFEFF/, "").trim().split(/\r?\n/);
const header = lines.shift().split(",");
const data = lines.map(line => {
  const fields = line.split(","); // fixed CSV contains no quoted fields
  assert.equal(fields.length, header.length);
  return Object.fromEntries(header.map((key, j) => [key, fields[j]]));
});
assert.equal(data.length, 480);
const numeric = data.map(r => Object.fromEntries(Object.entries(r).map(([k, v]) =>
  [k, k === "series" || k === "weeks" || v === "" ? v : Number(v)]))).reverse();
const indexed = new Map();
for (const r of numeric) {
  const key = [r.series, r.pixels, r.band_um, r.weeks, r.loss_uv, r.reading].join("/");
  assert(!indexed.has(key), "duplicate " + key);
  indexed.set(key, r);
  // Intersection of two sets in ten slots, inferred from separate marginals.
  const lo = Math.max(0, r.in_band_min + r.persistent_min - 10);
  assert.equal(r.skipped_min, lo, key);
  assert.equal(r.skipped_max, Math.min(r.in_band_max, r.persistent_max), key);
  assert.equal(r.one_link_lost_min, Math.max(0, lo - 1), key);
  assert.equal(r.animal_min, Math.ceil(lo / 2), key);
}

let comparisons = 0;
const failures = [];
for (const s of ["Reg-2.3", "Vit_D-15"]) for (const p of [0,1,2,3,4])
for (const b of [3,4,5,6]) for (const w of ["8+12","8+10+12"]) for (const m of [0,25,50]) {
  const args = [s,p,b,w,m];
  const get = (a, id) => indexed.get([...a,id].join("/"));
  const [x,y] = [get(args, 1), get(args, 2)];
  assert(x && y, args.join("/"));
  const strength = Math.min(x.guaranteed_one_uv, y.guaranteed_one_uv);
  const expected = {
    inBand:[Math.min(x.in_band_min,y.in_band_min), Math.max(x.in_band_max,y.in_band_max)],
    persistent:[Math.min(x.persistent_min,y.persistent_min), Math.max(x.persistent_max,y.persistent_max)],
    omitted:[Math.min(x.skipped_min,y.skipped_min), Math.max(x.skipped_max,y.skipped_max)],
    oneLost:Math.max(0,Math.min(x.skipped_min,y.skipped_min)-1),
    strength, guaranteedOwn:strength, perReading:2
  };
  assert.deepEqual(run(data, ...args.map(String), "0"), expected);
  const plain = ctx.omission(numeric, ...args, 0);
  assert.deepEqual(JSON.parse(JSON.stringify(plain)), expected);
  for (const gap of [0, 0.01, 100, 2*strength, 2*strength + 1, 5.6723]) {
    const out = run(numeric, ...args, gap);
    assert(Math.abs(out.guaranteedOwn - Math.max(0, strength - gap/2)) < 1e-10);
    assert.deepEqual({...out, guaranteedOwn:strength}, expected);
    comparisons++;
  }
  for (const r of [x,y]) {
    function compare(next, keys, sign) {
      const q = get(next, r.reading);
      for (const key of keys) {
        const diff = q[key] - r[key];
        if (sign ? diff * sign < 0 : diff !== 0)
          failures.push([args, next, r.reading, key, r[key], q[key]]);
      }
    }
    const low = ["in_band_min","persistent_min","skipped_min","one_link_lost_min"];
    const high = ["in_band_max","persistent_max","skipped_max"];
    if (p < 4) {
      compare([s,p+1,b,w,m], [...low,"guaranteed_one_uv"], -1);
      compare([s,p+1,b,w,m], high, 1);
    }
    if (b < 6) compare([s,p,b+1,w,m], [...low,...high,"guaranteed_one_uv"], 1);
    if (m < 50) {
      compare([s,p,b,w,m+25], [...low,...high], -1);
      compare([s,p,b,w,m+25], ["guaranteed_one_uv"], 0);
    }
    if (w === "8+12") compare([s,p,b,"8+10+12",m], [...low,...high,"guaranteed_one_uv"], -1);
  }
}
assert.deepEqual(failures, []);
const main = ["Reg-2.3",2,5,"8+12",0];
assert.equal(run(data,...main,100).guaranteedOwn, 2.84);
assert.equal(run(data,...main,105.68).guaranteedOwn, 0);
assert.equal(run(data,...main,105.67).guaranteedOwn, 0.005);
for (const bad of [-1,"",null,false,undefined,Infinity,NaN]) assert.throws(() => run(data,...main,bad));
const first = ["Reg-2.3",0,3,"8+12",0,0];
for (const bad of [data.slice(1), data.concat(data[0]), [{...data[0], reading:"2"}, ...data.slice(1)]])
  assert.throws(() => run(bad,...first));
console.log("PASS 480 rows, 240 reading envelopes, " + comparisons +
  " reference checks, monotonicity, invalid input and standalone script.");
