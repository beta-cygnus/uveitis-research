// Run with node exhaust.cjs or supply a directory containing math.js and fixtures.json.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const folder = process.argv[2] ? path.resolve(process.argv[2]) : __dirname;
const {grade, erg} = require(path.join(folder, 'math.js'));
const fx = JSON.parse(fs.readFileSync(path.join(folder, 'fixtures.json'), 'utf8'));
assert.deepEqual([fx.grade.length, fx.erg.length, fx.invalidGrade.length, fx.invalidErg.length],
                 [127, 190, 14, 22]);

// From fixtures.py after checking 550625 two-eye histories at both thresholds.
// To reproduce, run from this folder in Python
// import fixtures as f, hashlib
// f.exhaustive()
// a = bytes(6*x + 2*y + int(z) for i in f.all_grades() for x,y,z in [f.grade(*i)])
// print(hashlib.sha256(a).hexdigest())
const reference = '48f049019b1107af7e1f77a668df414b9800505d6e35d0f28cf924571a96df62';
const table = [];
for (const cap of [3,4]) for (let v0=0; v0<=8; v0++) for (let v1=0; v1<=8; v1++)
for (let s0=0; s0<=2*cap; s0++) for (let s1=0; s1<=2*cap; s1++) for (const k of [1,2]) {
  const args = [v0,v1,s0,s1,cap,k];
  const result = grade(...args);
  assert(Array.isArray(result) && result.length===3, 'Result shape for '+args);
  const [low,high,flat] = result;
  assert(Number.isInteger(low) && Number.isInteger(high) && low>=0 && low<=high &&
         high<=2 && typeof flat==='boolean', 'Result type or range for '+args);
  table.push(6*low+2*high+Number(flat));
}
assert.equal(table.length,21060);
assert.equal(createHash('sha256').update(Buffer.from(table)).digest('hex'),reference,
             'Grade sweep differs from the independent Python result');
for (const row of fx.grade) assert.deepEqual(grade(...row.slice(0,6)),row.slice(6),String(row));

const cuts = [0,10,20,25,30];
const coverage = new Map(cuts.map(p=>[p,[new Set(),new Set()]]));
function check(args,want) {
  const got = erg(...args);
  assert.deepEqual(got,want,'ERG '+args);
  got.forEach((flags,j)=>coverage.get(args[4])[j].add(flags.map(Number).join('')));
}
for (const row of fx.erg) check(row.slice(0,5),row.slice(5));

// Express the fall as an exact difference in integer millionths or their products.
// A zero cutoff still requires a strict fall. No converted decimal is a JS Number.
const grid = [1n,300000n,1000000n,123456789n,999999999999n,1000000000000n];
const decimal = n=>String(n/1000000n)+'.'+String(n%1000000n).padStart(6,'0');
let extra = 0;
for (const pct of cuts) {
  check(['10','10','10','20',pct],[[false,true,true],[false,false,false]]);
  extra++;
  const hit = (final,initial)=>final<initial && (initial-final)*100n>=BigInt(pct)*initial;
  const side = (a,b,c,d)=>[hit(c,a),hit(c,d),hit(c*b,a*d)];
  for (const r of grid) for (const l of grid) for (const R of grid) for (const L of grid) {
    check([...([r,l,R,L].map(decimal)),pct],[side(r,l,R,L),side(l,r,L,R)]);
    extra++;
  }
  for (const flags of coverage.get(pct)) assert.equal(flags.size,8,'Flag coverage at '+pct);
}
assert.equal(extra,6485);
let rejected = 0;
function invalid(fn,inputs) {
  assert.throws(()=>fn(...inputs),RangeError,'Expected RangeError for '+String(inputs));
  rejected++;
}
for (const args of fx.invalidGrade) invalid(grade,args);
for (const args of fx.invalidErg) invalid(erg,args);
for (let i=0; i<6; i++) for (const v of [NaN,Infinity,null,true,'1',undefined]) {
  const args = [1,1,1,1,3,1];
  args[i] = v;
  invalid(grade,args);
}
for (let i=0; i<4; i++) for (const v of [1,true,null,undefined,NaN,'00000001','1.0000001','1000000.000001','0.000000']) {
  const args = ['1','1','1','1',20];
  args[i] = v;
  invalid(erg,args);
}
for (const p of [NaN,Infinity,null,false,'20',undefined]) invalid(erg,['1','1','1','1',p]);
console.log('PASS '+table.length+' exhaustive grades, '+fx.grade.length+' grade fixtures, '+
            fx.erg.length+' ERG fixtures, '+extra+' extra ERGs, '+rejected+' invalid cases');
