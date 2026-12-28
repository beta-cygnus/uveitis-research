// Aggregate-only check of the published outcome columns. No identifiers or network.
'use strict';
function requireTrue(ok) {
  if (!ok) throw new Error('Check source edition, column order or aggregate count.');
}
function pair(text, kind) {
  const z = {};
  const pieces = text.trim().split(/;\s*/);
  for (const field of pieces) {
    const m = /^(Quiet|[0-9]+(?:\.[0-9]+)?\+?)\s+(OD|OS|OU)$/.exec(field);
    requireTrue(m);
    if (pieces.length > 1 && m[2] === 'OU') {
      requireTrue(kind==='fa' && text.trim().replace(/\s/g,'')==='2OD;0OU');
      return [null,null];  // Do not repair the ambiguous final angiography grade.
    }
    requireTrue(kind==='cells' || (m[1]!=='Quiet' && !m[1].endsWith('+')));
    const v = m[1]==='Quiet' ? 0 : Number(m[1].replace('+',''));
    requireTrue(kind==='cells' ? v>=0 && v<=4 :
                Number.isInteger(v) && (kind==='amp' ? v>0 : v>=0 && v<=4));
    for (const side of m[2]==='OU' ? ['OD','OS'] : [m[2]]) {
      requireTrue(!(side in z));
      z[side]=v;
    }
  }
  requireTrue('OD' in z && 'OS' in z);
  return [z.OD,z.OS];
}

function aggregate(lines) {
  requireTrue(lines.length===8);
  const groups = lines.map(line=>{
    const fields = line.split('\t');
    requireTrue(fields.length===6);
    const p = fields.map((f,j)=>pair(f,['cells','cells','amp','amp','fa','fa'][j]));
    return [0,1].map(i=>{
      const [v,w,a,b,f,g] = p.map(z=>z[i]);
      return {v,w,a,b,f,g};
    });
  });
  const cleared = groups.filter(t=>t.every(x=>x.v>0 && x.w===0));
  const rows = {
    all:groups,
    lower_cells:groups.map(t=>t.filter(x=>x.v>x.w)).filter(t=>t.length),
    both_cleared:cleared,
    both_cleared_and_final_FA0:cleared.filter(t=>t.every(x=>x.g===0))
  };
  const summary = {};
  for (const [key,people] of Object.entries(rows)) {
    const eyes=people.flat();
    const down=x=>x.b<x.a;
    const count = p=>eyes.filter(p).length;
    const known = eyes.filter(x=>x.g!==null && x.f!==null);
    summary[key]={
      people:people.length, eyes:eyes.length,
      fall:count(down), people_any:people.filter(t=>t.some(down)).length,
      people_both:people.filter(t=>t.filter(down).length===2).length,
      fall25:count(x=>4*x.b<=3*x.a), rise25:count(x=>4*x.b>=5*x.a),
      fall29:count(x=>100*x.b<=71*x.a), fall39:count(x=>100*x.b<=61*x.a),
      rise41:count(x=>100*x.b>=141*x.a), rise64:count(x=>100*x.b>=164*x.a),
      FA_complete:known.length, FA4_pre:known.filter(x=>x.f===4).length,
      FA4_post:known.filter(x=>x.g===4).length,
      FA4_post_fall25:known.filter(x=>x.g===4 && 4*x.b<=3*x.a).length
    };
  }
  const y=cleared.flat();
  const leave = cleared.map(t=>y.filter(x=>!t.includes(x)&&x.b<x.a).length);
  summary.both_cleared.pre_sum=y.reduce((s,x)=>s+x.a,0);
  summary.both_cleared.post_sum=y.reduce((s,x)=>s+x.b,0);
  summary.both_cleared.drop_one_person_falls=[Math.min(...leave),Math.max(...leave)];
  return summary;
}
module.exports = {aggregate,pair};

if (require.main === module) {
  const fs=require('node:fs');
  const path=require('node:path');
  const same=(a,b)=>requireTrue(JSON.stringify(a)===JSON.stringify(b));
  const s=JSON.parse(fs.readFileSync(path.join(__dirname,'counts.json'),'utf8'));
  for (const x of Object.values(s)) {
    requireTrue(x.fall===x.people_any+x.people_both);
    requireTrue(x.fall39<=x.fall29 && x.fall29<=x.fall25 && x.fall25<=x.fall);
    requireTrue(x.rise64<=x.rise41 && x.rise41<=x.rise25 && x.rise25+x.fall<=x.eyes);
    requireTrue(x.FA4_post<=x.FA_complete && x.FA_complete<=x.eyes);
  }
  const c=s.both_cleared;
  same([s.all.eyes,s.all.fall25,s.all.rise25],[16,2,6]);
  same([c.eyes,c.pre_sum,c.post_sum,c.fall,c.people_any,c.people_both],[12,3173,3663,5,4,1]);
  same(c.drop_one_person_falls,[c.fall-2,c.fall]);
  // Two of eight participants were in an earlier series. Enumerate the
  // possible exclusions by counts of absent / 0 / 1 / 2 falling-eye pairs.
  const types = [s.all.people-c.people,c.people-c.people_any,
                 c.people_any-c.people_both,c.people_both];
  const ranges=[];
  for (let i=0;i<4;i++) for (let j=i;j<4;j++) {
    if (!types[i] || types[j] <= Number(i===j)) continue;
    const removed = Number(i>0)+Number(j>0);
    const falls = c.fall-Math.max(0,i-1)-Math.max(0,j-1);
    ranges.push(falls/(c.eyes-2*removed));
  }
  same([Math.min(...ranges),Math.max(...ranges)],[2/8,5/8]);
  same(pair('2+ OS; 1+ OD','cells'),[1,2]);
  same(pair('2 OD; 0 OU','fa'),[null,null]);
  const demo='1+ OU\tQuiet OU\t100 OD; 200 OS\t75 OD; 250 OS\t3 OU\t0 OU';
  const example=aggregate(Array(8).fill(demo)).both_cleared;
  same([example.eyes,example.fall25,example.rise25,example.fall29],[16,8,8,0]);
  if (process.argv.length===4 && process.argv[2]==='--fields') {
    const lines=fs.readFileSync(process.argv[3],'utf8').trim().split(/\r?\n/);
    same(aggregate(lines),s);
    console.log('All published-column aggregates match.');
  } else {
    requireTrue(process.argv.length===2);
    console.log('PASS aggregate and synthetic checks. No source table read.');
  }
}
