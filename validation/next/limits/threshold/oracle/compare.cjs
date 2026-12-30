'use strict';
// Compare exact thresholds. An optimal h and its trough example need not be unique.
const assert = require('node:assert/strict');
const W = require('../../core.js');
const Eyes = require('../../profiles.js');
const T = require('../threshold.js');
const cases = require('./cases.json');
let tested = 0;
assert.equal(cases.length,34);
for (const {name,G,rows,expected} of cases) {
  const switched = rows.map(([arm,...rest]) => [arm === 'V' ? 'R' : 'V', ...rest]);
  const variants = [rows, [...rows].reverse(), switched];
  for (const [index,table] of variants.entries()) {
    const sep = index === 1 ? '\t' : ',';
    const text = [Eyes.header.split(','), ...table].map(r => r.join(sep)).join('\r\n');
    const result = T.evaluate(Eyes.read(text), G);
    for (const mode of ['common','group','animal','eye']) {
      const label = [name,mode,index].join(' ');
      const answer = result[mode];
      assert.equal(W.fraction(answer.E),expected[mode],label);
      assert.equal(answer.verified,true,label);
      if (name === 'fixed-three' || name === 'fixed-four') {
        assert.equal(answer.positive,true,label);
        assert.equal(W.fraction(answer.D),'0',label);
      }
      if (name === 'equal-peak-unequal-trough' || name === 'small-wave-large-error') {
        assert.equal(answer.positive,false,label);
        assert.equal(W.fraction(answer.D),name === 'small-wave-large-error' ? '0' : '25/2',label);
      }
      tested++;
    }
  }
}
assert.equal(tested,408);
console.log('PASS 136 exact peak thresholds, 136 reversed tables and 136 arm swaps');
