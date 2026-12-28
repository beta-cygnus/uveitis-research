// Two positive profiles, one unknown nondecreasing response. All decisions,
// including equality of inputs and interval merging, precede Number conversion.
(function (root) {
  'use strict';
  const UNIT = 1000000n;
  const zero = [0n, 1n], one = [1n, 1n];

  function decimal(value, allowZero = false) {
    if (typeof value !== 'string' || value.length > 15 ||
        !/^(?:0|[1-9][0-9]{0,7})(?:\.[0-9]{1,6})?$/.test(value)) {
      throw new TypeError('Use plain decimal strings with up to 8 whole and 6 fractional digits.');
    }
    const [whole, fraction = ''] = value.split('.');
    const units = BigInt(whole) * UNIT + BigInt(fraction.padEnd(6, '0'));
    if (!allowZero && units === 0n) throw new RangeError('Positive values required.');
    return units;
  }

  // A rational is [numerator, positive denominator]. null is an open upper limit.
  function cmp(a, b) {
    const d = a[0] * b[1] - a[1] * b[0];
    return d < 0n ? -1 : d > 0n ? 1 : 0;
  }
  const max = (a, b) => cmp(a, b) > 0 ? a : b;
  const number = a => Number(a[0]) / Number(a[1]);
  const error = ([a,b]) => number([a-b, a+b]);

  function union(parts) {
    const result = [];
    for (const [l, r] of parts.sort((a, b) => cmp(a[0], b[0]))) {
      const last = result[result.length - 1];
      if (last && last[1] === null) break;
      if (!last || cmp(l, last[1]) > 0) result.push([l, r]);
      else if (r === null || cmp(r, last[1]) > 0) last[1] = r;
    }
    return result.map(([l,r]) => [number(l), r === null ? null : number(r)]);
  }

  function analyze(input) {
    const arrays = [input.s, input.x, input.y];
    if (!arrays.every(v => Array.isArray(v) && v.length >= 2 && v.length <= 16 &&
                           v.length === arrays[0].length)) {
      throw new RangeError('Supply equal arrays of 2 to 16 strengths and peaks.');
    }
    const [s,x,y] = arrays.map(a => Array.from(a, v => decimal(v)));
    if (s.some((v,i) => i && v <= s[i-1])) {
      throw new RangeError('Strengths must increase strictly.');
    }
    const lo = [decimal(input.qmin), UNIT], hi = [decimal(input.qmax), UNIT];
    const e = decimal(input.e, true);
    if (cmp(lo, hi) > 0 || e >= UNIT) throw new RangeError('Check the input range and error fraction.');
    const h = [UNIT+e, UNIT-e];

    // Explicit pair constraints. At q = s_i/s_j, both directions apply.
    const pairs = [], cuts = [lo, hi];
    let w = one;
    for (let i = 0; i < s.length; ++i) {
      for (let j = 0; j < s.length; ++j) {
        if (i < j) w = max(w, max([x[i],x[j]], [y[i],y[j]]));
        const crossing = [s[i],s[j]];
        if (cmp(lo, crossing) < 0 && cmp(crossing, hi) < 0) cuts.push(crossing);
        pairs.push([crossing, [y[j],x[i]]]);
      }
    }
    const ordered = cmp(w, h) <= 0;
    let best = null;
    const parts = [];
    function inspect(q) {
      let low = zero, high = null;
      for (const [crossing, ratio] of pairs) {
        const order = cmp(q, crossing);
        if (order <= 0) low = max(low, ratio);
        if (order >= 0 && (!high || cmp(ratio, high) < 0)) high = ratio;
      }
      let required = max(w, low);
      if (high) required = max(required, [high[1], high[0]]);
      if (!best || cmp(required, best) < 0) best = required;
      if (!ordered) return;
      const a = [low[0]*h[1], low[1]*h[0]];
      const b = high && [high[0]*h[0], high[1]*h[1]];
      if (!b || cmp(a, b) <= 0) parts.push([a,b]);
    }

    // Each mediant lies strictly inside one open gap. Probe all boundaries too.
    let previous = null;
    for (const q of cuts.sort(cmp)) {
      if (previous && cmp(previous, q) === 0) continue;
      if (previous) inspect([previous[0]+q[0], previous[1]+q[1]]);
      inspect(q);
      previous = q;
    }
    const below = parts.some(([a]) => cmp(a,one) < 0);
    const above = parts.some(([,b]) => b === null || cmp(b,one) > 0);
    return {within: error(w), minimum: error(best), intervals: union(parts), below, above,
            fixed: cmp(best, h) <= 0, ordered};
  }

  const api = Object.freeze({analyze});
  if (typeof module === 'object' && module && module.exports) module.exports = api;
  else root.ProfileEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
