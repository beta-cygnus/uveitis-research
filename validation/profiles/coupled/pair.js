// Two ordered waves. Test a shared horizontal shift before projecting to gains.
// Exact decisions use BigInt. Only display endpoints are converted to Number.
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

  function cmp(a, b) {
    const d = a[0]*b[1] - a[1]*b[0];
    return d < 0n ? -1 : d > 0n ? 1 : 0;
  }
  const max = (a, b) => cmp(a, b) > 0 ? a : b;
  // null as an upper bound denotes infinity.
  const minHigh = (a, b) => !a || (b && cmp(a, b) > 0) ? b : a;
  const number = a => Number(a[0]) / Number(a[1]);

  function union(parts) {
    const merged = [];
    for (const [lo, hi] of parts.sort((a, b) => cmp(a[0], b[0]))) {
      const prev = merged[merged.length-1];
      if (prev && prev[1] === null) break;
      if (!prev || cmp(lo, prev[1]) > 0) merged.push([lo, hi]);
      else if (hi === null || cmp(hi, prev[1]) > 0) prev[1] = hi;
    }
    return merged.map(([lo, hi]) => [number(lo), hi === null ? null : number(hi)]);
  }

  function analyze(input) {
    const arrays = [input.s, input.xa, input.ya, input.xb, input.yb];
    if (!arrays.every(v => Array.isArray(v) && v.length >= 2 && v.length <= 16 &&
                           v.length === arrays[0].length)) {
      throw new RangeError('Supply equal arrays of 2 to 16 strengths and peaks.');
    }
    const [s, xa, ya, xb, yb] = arrays.map(a => Array.from(a, v => decimal(v)));
    if (s.some((v, i) => i && v <= s[i-1])) {
      throw new RangeError('Strengths must increase strictly.');
    }
    const lo = [decimal(input.qmin), UNIT], hi = [decimal(input.qmax), UNIT];
    const e = decimal(input.e, true);
    if (cmp(lo, hi) > 0 || e >= UNIT) throw new RangeError('Check the input range and error fraction.');

    // Each crossing contributes a lower and an upper scale bound for each wave.
    const order = [false, false], cuts = [lo, hi], pairs = [];
    for (let i = 0; i < s.length; ++i) {
      for (let j = 0; j < s.length; ++j) {
        const q = [s[i], s[j]];
        if (cmp(lo, q) < 0 && cmp(q, hi) < 0) cuts.push(q);
        const bounds = [[xa, ya], [xb, yb]].map(([x, y], k) => {
          if (i < j && (x[i]*(UNIT-e) > x[j]*(UNIT+e) ||
                        y[i]*(UNIT-e) > y[j]*(UNIT+e))) order[k] = true;
          return [[y[j]*(UNIT-e), x[i]*(UNIT+e)], [y[j]*(UNIT+e), x[i]*(UNIT-e)]];
        });
        pairs.push([q, bounds]);
      }
    }

    const possible = [false, false], parts = [];
    let separate = false;
    function inspect(q) {
      const lower = [zero, zero], upper = [null, null];
      for (const [crossing, bounds] of pairs) {
        const d = cmp(q, crossing);
        for (let k = 0; k < 2; ++k) {
          if (d <= 0) lower[k] = max(lower[k], bounds[k][0]);
          if (d >= 0) upper[k] = minHigh(upper[k], bounds[k][1]);
        }
      }
      const ok = order.map((failed, k) =>
        !failed && (upper[k] === null || cmp(lower[k], upper[k]) <= 0));
      if (ok[0]) possible[0] = true;
      if (ok[1]) possible[1] = true;
      if (!ok[0] || !ok[1]) return;
      separate = true;
      const a = max(lower[0], lower[1]), b = minHigh(upper[0], upper[1]);
      if (b === null || cmp(a, b) <= 0) parts.push([a, b]);
    }

    // Check each boundary and a mediant strictly inside each open gap.
    let previous = null;
    for (const q of cuts.sort(cmp)) {
      if (previous && cmp(previous, q) === 0) continue;
      if (previous) inspect([previous[0]+q[0], previous[1]+q[1]]);
      inspect(q);
      previous = q;
    }
    const single = order.map((failed, k) => !failed && !possible[k]);
    const common = parts.length > 0;
    const unit = parts.some(([a,b]) => cmp(a,one) <= 0 && (b === null || cmp(b,one) >= 0));
    const below = parts.some(([a]) => cmp(a,one) < 0);
    const above = parts.some(([,b]) => b === null || cmp(b,one) > 0);
    const status = order.some(Boolean) ? 'order' : single.some(Boolean) ? 'single' :
      !separate ? 'no_shared_q' : !common ? 'no_shared_g' : unit ? 'unit' : 'free_only';
    return {status, order, single, separate, common, unit, gains: union(parts), below, above};
  }

  const api = Object.freeze({analyze});
  if (typeof module === 'object' && module && module.exports) module.exports = api;
  else root.PairEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
