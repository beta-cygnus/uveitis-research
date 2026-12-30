'use strict';
const assert=require('node:assert/strict'), E=require('./profiles.js'), W=require('./core.js');
const cases=require('./profilecheck/cases.json');
let n=0;
for(const {name,rows,G,U,expected} of cases){
 const prep=E.prepare(rows),out=E.evaluate(rows,G,U);
 const rank={peak:0,over:1,fits:2,gain:3};
 let previous=0;
 for(const mode of E.MODES){
    const result=E.inside(prep,W.parse(G),W.parse(U),mode);
    assert.equal(result==='fits',expected[mode],name+'/'+mode);
    assert.equal(['fits','gain'].includes(out.states[mode]),expected[mode],name+'/'+mode);
    assert(rank[out.states[mode]]>=previous,name+' nested models');
    previous=rank[out.states[mode]];n++;
 }
 for(const a of Object.values(out.arms))if(a.D){
   assert(a.D.n>=0n && W.cmp(a.D,W.one)<=0);
 }
}
const rows=cases[0].rows;
const data=[E.header,...rows.map(r=>r.join(','))].join('\n');
for(const s of [data,data.replaceAll(',','\t')])assert.deepEqual(E.read(s),rows);
const only=E.evaluate(rows,'1.10','0');
// Later shares for the first V eye are 108/384 and 216/400.
assert.equal(W.fraction(only.arms.V.D),'207/800');
for(const a of [
  [],rows.slice(0,2),rows.concat([rows[0]]),
  rows.concat([['V','A1','R',1,1,1,1]]),
  rows.concat([['V','b1','R',1,1,1,1]]),
  rows.concat([['R','A5','X',1,1,1,1]]),
  rows.concat([['R','A5','R',1,1,'',1]]),
  rows.concat([['R','A5','R',1,'0',1,1]]),
  rows.concat([['R','A5','R',1,'1e2',1,1]]),
  rows.concat([['R','<b>','R',1,1,1,1]]),
  rows.concat([['R','A5','R',1,1,1]]),
  Array(257).fill(rows[0])
])assert.throws(()=>E.prepare(a));
assert.throws(()=>E.read('group,animal,eye,a,b,a,b'));
assert.throws(()=>E.read('group,animal\teye\ta0\tb0\ta1\tb1'));
assert.throws(()=>E.evaluate(rows,'0.99','0'));
assert.throws(()=>E.evaluate(rows,'1.1','-1'));
console.log('PASS',n,'eye profile decisions including nested modes and input validation');
