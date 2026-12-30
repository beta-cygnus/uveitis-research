'use strict';
const W=require('./core.js'), assert=require('node:assert/strict');
const fixtures=require('./testdata/cases.json');
const run=(r,v,G,shared)=>W.solve(r,v,G,shared);
let cases=0;
for(const {name,R,V,G,shared,U,U_nonnegative} of fixtures){
  const expected=U_nonnegative??U;
  for(const [r,v] of [[R,V],[V,R]]){
    const s=run(r,v,G,shared);
    assert.equal(s===null?null:W.fraction(s.U),expected,name);
    cases++;
  }
}
for(const x of ['','1,2','-3','NaN','Infinity','1e-2','5'.repeat(40),'1/0'])assert.throws(()=>W.parse(x));
assert.throws(()=>run([1,1,1,0],[1,1,1,1],1,false));
assert.throws(()=>run([1,1,1,1],[1,1,1,1],'.9',false));
console.log('PASS',cases,'exact tests including swapped groups, plus rejected input checks');
