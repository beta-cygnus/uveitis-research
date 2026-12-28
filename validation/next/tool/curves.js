/*
 * Rows in strength order 0.1, 0.3, 1, 3. Each is [a0,b0,a1,b1] in positive
 * magnitudes. Error is a fraction of the fitted response. Both waves share
 * the input ratio q and gain g. Output is a union of closed q intervals.
 * Exact feasibility uses the canonical decimal spelling of each Number.
 * Only conversion of final endpoints to the display type is approximate.
 */
function feasibleLightRatio(rows, error, slope, gainCap) {
  "use strict";
  if (!Array.isArray(rows) || rows.length !== 4) throw new TypeError("Expected four strength rows.");
  for (const row of rows) {
    if (!Array.isArray(row) || row.length !== 4) throw new TypeError("Expected four readings per row.");
    for (const v of row) {
      if (!Number.isFinite(v) || v <= 0) throw new TypeError("Use positive finite magnitudes.");
    }
  }
  if (!Number.isFinite(error) || error < 0 || error > 0.2) throw new RangeError("Error must be a fraction from 0 to 0.2.");
  if (![0.5, 1, 2, 4, 8].includes(slope)) throw new RangeError("Unsupported slope limit.");
  if (![1, 1.10, 1.15, 1.25, 1.5, Infinity].includes(gainCap)) throw new RangeError("Unsupported gain limit.");

  // A positive rational is [numerator, denominator]. Avoid logs and epsilon
  // tests even for equal inputs, singletons and disconnected feasible sets.
  function decimal(value) {
    const [mantissa, exponent = "0"] = String(value).split("e");
    const [whole, part = ""] = mantissa.split(".");
    const n = BigInt(whole + part);
    const p = Number(exponent) - part.length;
    return p < 0 ? [n, 10n ** BigInt(-p)] : [n * 10n ** BigInt(p), 1n];
  }
  const mul = (x, y) => [x[0] * y[0], x[1] * y[1]];
  const invert = x => [x[1], x[0]];
  const sq = x => mul(x, x);
  const lt = (x, y) => x[0] * y[1] < x[1] * y[0];
  const one = [1n, 1n];
  const k = 2 * slope;  // integer
  const [e, d] = decimal(error);
  const ratio = sq([d + e, d - e]);
  const cap = gainCap === Infinity ? null : sq(decimal(gainCap));
  const strength = [1n, 3n, 10n, 30n].map(x => x ** BigInt(k));
  const values = rows.map(row => row.map(v => sq(decimal(v))));
  const maxPower = [3n ** BigInt(2 * k), 1n];

  // Q = q^k, G = g^2. Store only the tightest Q^a G^b <= r per a,b.
  // Row and column indices run from -1 to 1 shifted up by one.
  function tighten(rules, a, b, r) {
    const line = rules[b + 1];
    if (!line[a + 1] || lt(r, line[a + 1])) line[a + 1] = r;
  }

  // A possible squared response interval is bounded by terms r Q^a G^b.
  // Multiply all lower and upper endpoints by (1+error)^2. Moving along
  // an increasing segment expands only the upper endpoint. A decreasing
  // segment expands only the lower. Intersect with the next observation.
  function chain(order, wave, peak, rules) {
    const lows = [], highs = [];
    function compare(lower, upper) {
      tighten(rules, lower.a - upper.a, lower.b - upper.b,
              mul(upper.r, invert(lower.r)));
    }
    for (let i = 0; i < order.length; i++) {
      const [j, t] = order[i];
      if (i) {
        const [prev, u] = order[i - 1];
        const rise = i <= peak;
        const factor = rise ? [strength[j], strength[prev]] : [strength[prev], strength[j]];
        for (const term of rise ? highs : lows) {
          term.r = mul(term.r, factor);
          term.a += rise ? t - u : u - t;
        }
      }
      const h = values[j][wave + 2 * t];
      const low = {r: h, a: 0, b: -t}, high = {r: mul(h, ratio), a: 0, b: -t};
      for (const other of highs) compare(low, other);
      for (const other of lows) compare(other, high);
      lows.push(low);
      highs.push(high);
    }
  }

  // Combining every gain lower and upper bound leaves Q^a <= r with
  // |a| <= 2. Thus the interval for W = Q^2 has rational endpoints.
  function project(rules, bright) {
    let left = bright ? one : invert(maxPower), right = bright ? maxPower : one;
    function accept(a, r) {
      if (a === 0) return !lt(r, one);
      const edge = Math.abs(a) === 1 ? sq(r) : r;
      if (a < 0 && lt(left, invert(edge))) left = invert(edge);
      if (a > 0 && lt(edge, right)) right = edge;
      return !lt(right, left);
    }
    const [inverse, direct, upper] = rules;
    for (let i = 0; i < 3; i++) {
      if (direct[i] && !accept(i - 1, direct[i])) return null;
      if (!inverse[i]) continue;
      for (let j = 0; j < 3; j++) {
        if (upper[j] && !accept(i + j - 2, mul(inverse[i], upper[j]))) return null;
      }
    }
    return [left, right];
  }

  // Adjacent strengths are at least threefold apart. Within [1/3,3],
  // these two orders suffice. At equal inputs the segment length is zero.
  const spans = [];
  for (const bright of [false, true]) {
    const order = [];
    for (let j = 0; j < 4; j++) {
      for (const t of bright ? [0, 1] : [1, 0]) order.push([j, t]);
    }
    const base = [[], [], []];
    if (cap) {
      tighten(base, 0, -1, cap);
      tighten(base, 0, 1, cap);
    }
    chain(order, 0, 7, base);  // nondecreasing a magnitude
    for (let peak = 0; peak < 8; peak++) {
      const rules = base.map(line => line.slice());
      chain(order, 1, peak, rules);
      const interval = project(rules, bright);
      if (interval) spans.push(interval);
    }
  }

  spans.sort(([x], [y]) => lt(x, y) ? -1 : lt(y, x) ? 1 : 0);
  const merged = [];
  for (const [left, right] of spans) {
    const last = merged[merged.length - 1];
    if (!last || lt(last[1], left)) merged.push([left, right]);
    else if (lt(last[1], right)) last[1] = right;
  }
  function endpoint([n, d]) {
    // W is bounded by 3^±32. Divide at fixed precision before conversion
    // so even very large or small entered amplitudes cannot overflow.
    const w = Number(n * 10n ** 36n / d) / 1e36;
    const q = Math.min(3, Math.max(1 / 3, w ** (1 / (2 * k))));
    // Preserve the exact unchanged-input decision even for a gap too
    // narrow to represent as a Number next to 1.
    if (n === d) return 1;
    return n < d ? Math.min(q, 1 - Number.EPSILON / 2) : Math.max(q, 1 + Number.EPSILON);
  }
  return merged.map(([lo, hi]) => [endpoint(lo), endpoint(hi)]);
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = feasibleLightRatio;
  module.exports.feasibleLightRatio = feasibleLightRatio;
}
