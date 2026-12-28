// Offline. Run node parity.cjs [--python PYTHON] [--base PATH_TO_VALIDATION_PROFILES].
// Python is used only by this test. The browser engine has no I/O dependencies.
'use strict';
const assert = require('node:assert/strict');
const {spawnSync} = require('node:child_process');
const {readFileSync} = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {analyze} = require('./profiles.js');
let base = __dirname, python = process.env.PYTHON || 'python';
for (let i = 2; i < process.argv.length; i += 2) {
  const value = process.argv[i+1];
  if (process.argv[i] === '--base' && value) base = path.resolve(value);
  else if (process.argv[i] === '--python' && value) python = value;
  else throw new Error('Usage: node parity.cjs [--python PYTHON] [--base PATH_TO_VALIDATION_PROFILES]');
}

// Exercise both entry points, with no DOM, file or network services on window.
const browser = {window: {}};
vm.runInNewContext(readFileSync(path.join(__dirname, 'profiles.js'), 'utf8'), browser);
const inPage = browser.window.ProfileEngine.analyze;
const gap = {s:['1','3'], x:['1','4'], y:['2','6'], qmin:'0.5', qmax:'2', e:'0'};
const flip = {...gap, x:['11','9'], y:['10','10'], e:'0.1'};
const high = '99999999.999999', low = '0.000001';
const grid = Array.from({length:16}, (_,i) => String(i*i+i+1));
const examples = [
  gap, {...gap,qmin:'1',qmax:'1'}, {...gap,qmin:'3',qmax:'3'},
  {...gap,qmin:'4',qmax:'4'}, {...gap,qmin:'0.2',qmax:'0.2'},
  flip, {...flip,e:'0.099999'},
  {...gap,x:['1','1'],y:['1','1'],qmin:'1.0000',qmax:'1'},
  {...gap,s:['0.1','0.3'],qmin:'3',qmax:'3.000000'},
  {...gap,s:['0.1','0.3'],qmin:'2.999999',qmax:'3'},
  {...gap,s:['0.1','0.3'],qmin:'3',qmax:'3.000001'},
  {...gap,s:['1','2','3'],x:['3','5','7'],y:['6','10','14'],qmin:'1',qmax:'1'},
  {...gap,s:[low,high],x:[low,low],y:[high,high],e:'0.999999'},
  {...gap,s:['99999999.999998',high],x:[low,high],y:[low,high]},
  {...gap,s:grid,x:grid,y:grid.slice().reverse(),qmin:low,qmax:high,e:'0.999999'}
];
assert.deepEqual(analyze(gap), {within:0, minimum:0, intervals:[[0.5,1.5],[2,6]], fixed:true, ordered:true, below:true, above:true});
assert.deepEqual(analyze(examples[1]).intervals, []);
assert.equal(analyze(examples[1]).ordered, true);
assert.deepEqual(analyze(examples[2]).intervals, [[0.5,0.5]]);
assert.deepEqual(analyze(examples[3]).intervals, [[0,0.5]]);
assert.deepEqual(analyze(examples[4]).intervals, [[6,null]]);
assert.equal(analyze(flip).fixed, true);
assert.equal(analyze(flip).within, 0.1);
assert.equal(analyze(examples[6]).ordered, false);
assert.deepEqual(analyze(examples[8]), analyze(examples[2]));
assert.deepEqual(analyze(examples[11]).intervals, [[2,2]]);
assert.equal(analyze(examples[11]).fixed, false);

const invalid = [
  null, undefined, {}, {...gap,s:null}, {...gap,x:'12'}, {...gap,y:new Array(2)},
  {...gap,s:['1'],x:['1'],y:['1']}, {...gap,x:['1']},
  {...gap,s:['1','1.0']}, {...gap,s:['2','1']},
  {...gap,qmin:'3'}, {...gap,qmax:'0'}, {...gap,e:'1'}, {...gap,e:'1.1'},
  {...gap,x:['1','0']}, {...gap,y:['0.000000','1']}, {...gap,s:['0','1']},
  {...gap,s:grid.concat('300'),x:grid.concat('300'),y:grid.concat('300')}
];
for (const bad of ['', '.5','1.','00','01','-1','+1',' 1','1 ','1\n','1e2','1/2',
                   '0,3','\u0661','100000000','1.0000000','NaN','Infinity',1,null,[],true]) {
  invalid.push({...gap,x:['1',bad]}, {...gap,e:bad}, {...gap,qmax:bad});
}
for (const input of invalid) {
  assert.throws(() => analyze(input));
  assert.throws(() => inPage(input));
}

// Build reference answers from the Python fraction engine, including the
// published control's two study keys, both pairs of blocks, both grids and
// three q ranges. Preserve decimal inputs through a checked exact conversion.
const reference = [
  'import json, sys',
  'from fractions import Fraction',
  'from profile_bounds import prepare',
  'from control import dataset, records, LEVELS, LIGHT',
  'def draw(d):',
  '    m=prepare(*(d[k] for k in ("s","x","y","qmin","qmax")))',
  '    e=Fraction(d["e"])',
  '    a,b=m.order_error(),m.requirement()[0]',
  '    parts=[[float(l),float(h) if h is not None else None] for l,h in m.intervals(e)]',
  '    below=any(l<1 for l,h in m.intervals(e))',
  '    above=any(h is None or h>1 for l,h in m.intervals(e))',
  '    print(json.dumps([d,dict(within=float(a),minimum=float(b),intervals=parts,ordered=a<=e,fixed=b<=e,below=below,above=above)]))',
  'def decimal(z):',
  '    value=format(float(z),".2f")',
  '    if Fraction(value)!=z: raise ValueError("Check amplitude units")',
  '    return value',
  'for case in json.load(sys.stdin): draw(case)',
  'data=dataset()',
  'for key in ("key","name"):',
  '    for first in (1,2):',
  '        for _,_,a,b in records(data,key,first):',
  '            for j in (6,0):',
  '                x,y=[list(map(decimal,p[j:])) for p in (a,b)]',
  '                for _,lo,hi in LIGHT:',
  '                    for e in ("0","0.05","0.10","0.20"):',
  '                        draw(dict(s=LEVELS[j:],x=x,y=y,qmin=str(lo),qmax=str(hi),e=e))'
].join('\n');
const result = spawnSync(python, ['-B','-S','-c', reference], {
  cwd:base, encoding:'utf8', input:JSON.stringify(examples), maxBuffer:4*1024*1024,
  windowsHide:true
});
if (result.error) throw result.error;
assert.equal(result.status, 0, result.stderr || 'Python comparison failed');
const cases = result.stdout.trim().split(/\r?\n/).map(line => JSON.parse(line));
assert.equal(cases.length, examples.length + 240*4);

function equalNumber(found, expected) {
  if (expected === 0 || expected === null) return assert.equal(found, expected);
  assert.ok(Number.isFinite(found) && Math.abs(found-expected) <= 4*Number.EPSILON*expected,
            'Unexpected numeric endpoint or error');
}
for (const [input,want] of cases) {
  const before = JSON.stringify(input);
  const got = analyze(input);
  assert.equal(JSON.stringify(inPage(input)), JSON.stringify(got));
  assert.equal(JSON.stringify(input), before);
  assert.deepEqual(Object.keys(got).sort(), Object.keys(want).sort());
  assert.equal(got.ordered, want.ordered);
  assert.equal(got.fixed, want.fixed);
  assert.equal(got.below, want.below);
  assert.equal(got.above, want.above);
  equalNumber(got.within, want.within);
  equalNumber(got.minimum, want.minimum);
  assert.equal(got.intervals.length, want.intervals.length);
  got.intervals.forEach((pair,i) => {
    assert.equal(pair.length, 2);
    pair.forEach((value,j) => equalNumber(value, want.intervals[i][j]));
  });
}
console.log('ProfileEngine parity passed for both exports, 240 rabbit scenarios x 4 errors,',
            examples.length, 'examples and', invalid.length, 'invalid inputs.');
