// Run node parity.cjs [--python PATH]. Node and Python standard libraries only.
'use strict';
const assert = require('node:assert/strict');
const path = require('node:path');
const vm = require('node:vm');
const {readFileSync} = require('node:fs');
const {spawnSync} = require('node:child_process');
let base = __dirname, python = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
for (let j=2; j<process.argv.length; j+=2) {
  const value = process.argv[j+1];
  if (process.argv[j] === '--python' && value) python = value;
  else if (process.argv[j] === '--base' && value) base = path.resolve(value);
  else throw new Error('Usage: node parity.cjs [--python PATH] [--base PATH_TO_COUPLED]');
}
const file = path.join(base, 'pair.js');
const {analyze} = require(file);
const page = {window:{}};
vm.runInNewContext(readFileSync(file, 'utf8'), page);
const browser = page.window.PairEngine.analyze;

const two = {s:['1','3'], xa:['2','4'], ya:['1','2'], xb:['2','4'], yb:['3','6'],
             qmin:'0.5', qmax:'2', e:'0'};
const split = {...two, s:['1','3','9'], xa:['1','2','10'], ya:['1','2','2'],
               xb:['1','2','2'], yb:['1','2','10']};
const tie = {...two, s:['0.1','0.3'], xa:['1','4'], ya:['2','6'], xb:['1','4'], yb:['2','6'],
             qmin:'3', qmax:'3.000000'};
const flat = {...two, xa:['11','9'], ya:['10','10'], xb:['10','10'], yb:['10','10']};
const wide = Array.from({length:16}, (_,i)=>String(1+i*i));
const examples = [
  two, {...two,e:'0.10'}, {...two,e:'0.11'}, {...two,e:'0.199999'}, {...two,e:'0.2'},
  {...two,qmin:'0.3',qmax:'4'}, split, {...split,qmax:'1'},
  {...split,xa:['3','1','1'],qmax:'1'}, tie, {...tie,qmax:'3.000001'},
  {...flat,e:'0.099999'}, {...flat,e:'0.1'},
  {...two,s:wide,xa:wide,ya:wide,xb:wide,yb:wide,qmin:'0.000001',qmax:'99999999.999999'},
  {...two,s:['99999999.999998','99999999.999999'],xa:['0.000001','99999999.999999'],e:'0.999999'}
];
assert.deepEqual(examples.slice(0,5).map(v=>analyze(v).status),
                 ['no_shared_g','no_shared_g','free_only','free_only','unit']);
assert.deepEqual(analyze(examples[4]).gains, [[0.5,0.75],[1,1.5]]);
assert.deepEqual(analyze(examples[5]).gains, [[0,0.25],[3,null]]);
assert.deepEqual(analyze(tie).gains, [[0.5,0.5]]);
assert.equal(analyze(examples[11]).status, 'order');
assert.equal(analyze(examples[12]).unit, true);
assert.deepEqual([...new Set(examples.map(v=>analyze(v).status))].sort(),
                 ['free_only','no_shared_g','no_shared_q','order','single','unit']);

// Shared domain failures versus Python. Lexical and length limits below are JS-specific.
const rejected = [{...two,s:['1','1.0']},{...two,s:['3','1']},{...two,xa:['2','0']},
                  {...two,yb:['3','-1']},{...two,ya:['1']},{...two,xb:['NaN','3']},
                  {...two,qmin:'0'},{...two,qmax:'0.1'},{...two,e:'1'},{...two,e:'-0.1'}];
const invalid = [null,{}, {...two,ya:new Array(2)},
                 {...two,s:['1'],xa:['1'],ya:['1'],xb:['1'],yb:['1']},
                 {...two,s:wide.concat('500'),xa:wide.concat('1'),ya:wide.concat('1'),
                  xb:wide.concat('1'),yb:wide.concat('1')}];
for (const bad of ['','01','.1','1.','+1',' 1','1\n','1/2','1e1','0.0000001','100000000','\u0661',1,null]) {
  invalid.push({...two,ya:['1',bad]}, {...two,qmax:bad}, {...two,e:bad});
}
for (const v of rejected.concat(invalid)) {
  assert.throws(()=>analyze(v));
  assert.throws(()=>browser(v));
}

const reference = String.raw`
import csv, json, sys
from pathlib import Path
from itertools import product
sys.path.insert(0,str(Path.cwd().parent))
from pair import analyze
from control import dataset

def solve(row):
    return analyze(*(row[k] for k in ('s','xa','ya','xb','yb','qmin','qmax','e')))

def case(row):
    fit = solve(row)
    want = {k:getattr(fit,k) for k in ('status','order','single','separate','common','unit')}
    want['gains'] = [[float(a),None if b is None else float(b)] for a,b in fit.gains]
    want['below'] = any(a<1 for a,b in fit.gains)
    want['above'] = any(b is None or b>1 for a,b in fit.gains)
    print(json.dumps([row,want]))

examples,rejected = json.load(sys.stdin)
for row in rejected:
    try: solve(row)
    except ValueError: continue
    raise ValueError('Python accepted invalid input')
for row in examples: case(row)

def index(rows):
    table = {(int(r['rank']),int(r['block']),r['strength']):r for r in rows}
    if len(rows)!=len(table): raise ValueError('Duplicate source key')
    return table

def read(name):
    with open(name,encoding='ascii',newline='') as f: return list(csv.DictReader(f))

waves = [(index(read('../direction/n1.csv')+read('n1_10.csv')), '_N1_uV_x100'),
         (index(dataset()), '_uV_x100')]
s = ['0.1','0.3','1','3','10']
for i, block, side in product(range(1,6),(1,2),'RL'):
    # Both source amplitudes are integer hundredths of a microvolt.
    arrays=[]
    for table,suffix in waves:
        for t in (block,block+1):
            peak=[int(table[i,t,level][side+suffix]) for level in s]
            if min(peak)<=0: raise ValueError('Unexpected nonpositive on primary grid')
            arrays.append([f'{v//100}.{v%100:02}' for v in peak])
    for lo,e in product(('0.5','1'),('0.05','0.10','0.20')):
        case(dict(zip(('xa','ya','xb','yb'),arrays),s=s,qmin=lo,qmax='2',e=e))
`;
const ref = spawnSync(python,['-B','-S','-c',reference],{
  cwd:base,encoding:'utf8',input:JSON.stringify([examples,rejected]),windowsHide:true
});
if (ref.error) throw ref.error;
assert.equal(ref.status,0,ref.stderr);
const rows = ref.stdout.trim().split(/\r?\n/).map(v=>JSON.parse(v));
assert.equal(rows.length,examples.length+120);
for (const [v,want] of rows) {
  const before = JSON.stringify(v);
  const got = analyze(v);
  assert.equal(JSON.stringify(browser(v)),JSON.stringify(got));
  assert.equal(JSON.stringify(v),before);
  const {gains, ...fields} = got;
  const {gains:expected, ...flags} = want;
  assert.deepEqual(fields, flags);
  assert.equal(gains.length,expected.length);
  for (const [i,pair] of gains.entries()) {
    assert.equal(pair.length,2);
    pair.forEach((value,j)=>{
      const ref = expected[i][j];
      if (ref===null || ref===0) assert.equal(value,ref);
      else assert.ok(Number.isFinite(value) && Math.abs(value-ref)<=4*Number.EPSILON*ref);
    });
  }
}
console.log('PASS Both two-wave exports and Python, 120 rabbit scenarios,',examples.length,
            'synthetic cases, six outcomes,',rejected.length,'shared and',invalid.length,'JS-only input rejections.');
