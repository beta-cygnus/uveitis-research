'use strict';
const assert=require('node:assert/strict');
const path=require('node:path'),fs=require('node:fs'),vm=require('node:vm');
const location=path.resolve(process.argv[2]||path.join(__dirname,'..'));
const W=require(path.join(location,'core.js')), Eyes=require(path.join(location,'profiles.js'));
const T=vm.runInNewContext(fs.readFileSync(path.join(__dirname,'threshold.js'),'utf8')+'\nPeakThreshold;', {WaveCheck:W,EyeCheck:Eyes});
const parse=s=>Eyes.read(Eyes.header+'\n'+s);
const rows=parse('R,a,R,10,30,10,30\nV,b,L,10,30,18,48');
const fmt=({E,D,positive,negativeP,verified})=>[W.fraction(E),W.fraction(D),positive,negativeP,verified];
for(const x of Object.values(T.evaluate(rows,'1')))
  assert.deepEqual(fmt(x),['5/2','2',true,false,true]);
const z=T.evaluate(rows,'2');
assert.deepEqual(fmt(z.common),['5/3','4/3',true,false,true]);
for(const mode of ['group','animal','eye'])
  assert.deepEqual(fmt(z[mode]),['0','2/3',true,false,true]);
const signs=parse('R,a,R,10,1,10,1\nV,b,L,10,1,10,1');
assert.deepEqual(fmt(T.evaluate(signs,1).eye),['0','0',true,true,true]);
const failed=parse('R,a,R,1,10,1,10\nV,b,L,1,10,101,110');
assert.deepEqual(fmt(T.evaluate(failed,1).common),['0','25',false,false,true]);
const paired=parse('R,a,R,10,30,10,30\nR,a,L,10,30,10,30\nV,b,L,10,30,18,48');
for(const mode of Eyes.MODES)
  assert.deepEqual(fmt(T.solve(Eyes.prepare(paired),W.parse(2),mode)),fmt(z[mode]));
assert.throws(()=>T.evaluate(rows,'0.99'));
assert.throws(()=>T.evaluate(rows.concat([rows[0]]),1));
console.log('PASS exact peak threshold, interpolation, positivity, negative peak, paired weights and validation');
