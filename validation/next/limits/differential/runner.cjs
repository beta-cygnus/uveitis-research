'use strict';
// Evaluate a local module once, returning exact fractions. No transmitted data.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {performance}=require('node:perf_hooks');
const W = require(process.argv[2]);
const input = JSON.parse(fs.readFileSync(0,'utf8'));
const fixed = [1,2,3,4];
let badChecks=0;
function mustFail(call) {
  let failed=false;
  try { call(); } catch(e) { failed=true; }
  if(!failed) throw Error('Expected rejection: '+call);
  badChecks++;
}
const bad = ['',' ','.','..','1..0','-1','+3','1e+5','1,00','NaN','Infinity','1/2','0x10',
             '1 0','1\n2','null','1'.repeat(33),null,undefined,false,true,NaN,Infinity,{},[]];
for(const badValue of bad) {
  mustFail(()=>W.parse(badValue));
  mustFail(()=>W.solve(fixed,fixed,badValue));
  for(let i=0;i<4;i++){
    const cur=fixed.slice(); cur[i]=badValue;
    mustFail(()=>W.solve(cur,fixed,1,true));
    mustFail(()=>W.solve(fixed,cur,1.25,false));
  }
}
for(const x of [0,'0.00','.000','.9999999999999999999999999999']){
  mustFail(()=>W.solve(fixed,fixed,x));
}
for(const group of [null,{},'1234',[1],[1,2,3],[1,2,3,4,5],[0,2,3,4],[1,2,3,0],Array(4)]) {
  mustFail(()=>W.solve(fixed,group,1.1));
  mustFail(()=>W.solve(group,fixed,1.1));
}
mustFail(()=>W.parse([1]));
mustFail(()=>W.solve([1,[1],1,1],fixed,1.1));
mustFail(()=>W.solve(fixed,fixed,[1.1]));
mustFail(()=>W.solve([1,,1,1],fixed,1.1));
for(const s of [0,1,'false','true',{},[],null]) mustFail(()=>W.solve(fixed,fixed,1.1,s));
assert.equal(badChecks,283);
const diff=(a,b)=>W.show(W.minus(W.parse(a),W.parse(b)));
assert.equal(diff('1','1.001'),'between −0.01 and 0');
assert.equal(diff('1.001','1'),'<0.01');
assert.equal(diff('1.005','1'),'0.01');
assert.equal(diff('1','1.005'),'−0.01');
assert.equal(diff('1.019','1.019'),'0.00');
assert.equal(diff('123456789012345678901.06','123456789012345678901.07'),'−0.01');
assert.equal(W.show(null),'—');
assert.deepEqual(W.solve(fixed,fixed,1),W.solve(fixed,fixed,1,false));
const fmt=W.fraction;
const results=input.rows.map(([R,V,G,shared])=>{
  const fit=W.solve(R,V,G,shared);
  const witness=fit?[fit.U,fit.gR,fit.gV,fit.uR,fit.uV,...fit.delta].map(fmt):null;
  return [W.contrasts(R,V,G).map(fmt),witness];
});
const timing=[];
if(input.time) {
  // Reuse ordinary and degenerate cases. Exclude startup, I/O, UI and Python.
  const xs=input.rows.slice(0,56);
  let guard=0;
  for(let r=0;r<6;r++){
    const t=performance.now();
    for(let i=0;i<20;i++) for(const x of xs) guard += Number(!!W.solve(...x));
    if(r>0)timing.push((performance.now()-t)/(20*xs.length));
  }
  if(guard===0)throw Error('No solution in benchmark');
}
process.stdout.write(JSON.stringify({badChecks,results,timing}));
