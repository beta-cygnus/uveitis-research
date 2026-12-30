'use strict';
// Local replay only. The calling process sends anonymous rows over stdin.
const fs=require('node:fs'),path=require('node:path');
const limits=path.resolve(process.argv[2] || path.join(__dirname,'../../next/limits'));
const W=require(path.join(limits,'core.js'));
const T=require(path.join(limits,'threshold/threshold.js'));
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const output=[];
for (const {rows,G} of input) {
  const results=T.evaluate(rows,G);
  output.push(['common','group','animal','eye'].map(k=>{
    const z=results[k];
    if (!z.verified) throw Error('Failed equality check');
    return [W.fraction(z.E),W.fraction(z.D),z.positive];
  }));
}
process.stdout.write(JSON.stringify(output));
