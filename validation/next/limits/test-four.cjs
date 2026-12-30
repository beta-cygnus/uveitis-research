'use strict';
const assert=require('node:assert/strict'),E=require('./profiles.js'),W=require('./core.js');
const cases=require('./crosscheck/cases.json');
let n=0;
for(const {name,rows,G,U,expected} of cases){
 const prep=E.prepare(rows,true),res=E.evaluate(rows,G,U,true);
 assert.deepEqual(E.read([E.header4,...rows.map(r=>r.join(','))].join('\n'),true),rows);
 for(const mode of E.FOUR){
    const result=E.inside(prep,W.parse(G),W.parse(U),mode);
    assert.equal(result==='fits',expected[mode],name+' / '+mode);
    assert.equal(['fits','gain'].includes(res.states[mode]),expected[mode]);
    n++;
 }
 const toggle=(r,pos)=>r.map(([k,...xs])=>[pos? k[0]+(1-Number(k[1])):(k[0]==='A'?'B':'A')+k[1],...xs]);
 for(const change of [0,1]){
   const rev=E.evaluate(toggle(rows,change),G,U,true);
   assert.deepEqual(rev.states,res.states);
   assert.deepEqual(E.contrast(rev.arms).interaction.map(W.neg),E.contrast(res.arms).interaction);
 }
}
function demo(b0){
  return [300,290,b0,270].map((b,i)=>[E.cells[i],'t'+i,'L','100','300','100',String(b)]);
}
const yes=(a,g,u)=>['fits','gain'].includes(E.evaluate(demo(a),g,u,true).states.cell);
for (const a of [280,300,260]) {
 const res=E.evaluate(demo(a),'1','0',true);
 assert.deepEqual(E.contrast(res.arms).interaction.map(W.fraction),['0',String(280-a),String(280-a)]);
 assert.equal(yes(a,'1','0'),a===280);
}
for(const [a,below,above,shiftLow,shiftHigh] of [
 [300,'1.732050','1.732051','2.17788','2.17789'],
 [260,'1.414213','1.414214','2.14790','2.14791']
]){
 assert.equal(yes(a,below,'0'),false);assert.equal(yes(a,above,'0'),true);
 assert.equal(yes(a,'1.10',shiftLow),false);assert.equal(yes(a,'1.10',shiftHigh),true);
 assert.equal(yes(a,'1.02','10000'),false);
}
assert.throws(()=>E.evaluate(demo(280).slice(0,3),'1','0',true));
assert.throws(()=>E.evaluate(demo(280).concat([['A0','t1','R',1,1,1,1]]),'1','0',true));
assert.throws(()=>E.evaluate(demo(280),'1','0',false));
assert.throws(()=>E.read(E.header,true));
console.log('PASS',n,'four-cell decisions, both label swaps, missing cells, and exact threshold checks');
