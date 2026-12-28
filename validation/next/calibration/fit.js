// One positive gain across all strengths. Signed offsets are shared by
// the two magnitudes at each strength. Return exact fractions, or null.
function recordingFit(steps, pct) {
  "use strict";
  const unit = 1000000n;
  function decimal(x) {
    const msg = "Use plain decimal strings with 1–6 whole and up to 6 fractional digits.";
    if (typeof x !== "string" || x.length > 13) throw new TypeError(msg);
    const [whole, part = "", extra] = x.split(".");
    if (extra !== undefined || !whole || whole.length > 6 || part.length > 6 ||
        x.endsWith(".") || (whole.length > 1 && whole[0] === "0") ||
        [...whole + part].some(c => c < "0" || c > "9")) throw new TypeError(msg);
    return BigInt(whole)*unit + BigInt(part.padEnd(6,"0"));
  }
  if (!Array.isArray(steps) || !steps.length || steps.length > 16)
    throw new RangeError("Expected 1 to 16 steps.");
  const p = decimal(pct);
  if (p > 50n*unit) throw new RangeError("Percentage must be between 0 and 50.");
  const minus = 100n*unit - p, plus = 100n*unit + p;
  // Multiply every fitted interval by the common scale minus*plus/100.
  const data = Array.from(steps, row => {
    if (!Array.isArray(row) || row.length !== 4)
      throw new TypeError("Each step needs exactly four magnitudes.");
    const [a,b,c,d] = Array.from(row, decimal);
    if (!a || !b || !c || !d) throw new RangeError("Positive magnitudes required.");
    return [[a*minus,a*plus,c*minus,c*plus], [b*minus,b*plus,d*minus,d*plus]];
  });

  // A fraction has a positive denominator. Only the upper bound may be infinite.
  const lt = ([a,b],[c,d]) => a*d < c*b;
  const max = (a,b) => lt(a,b) ? b : a;
  const min = (a,b) => a === null || lt(b,a) ? b : a;
  function text([n,d]) {
    let x = n, y = d;
    while (y) [x,y] = [y,x%y];
    return d === x ? String(n/x) : String(n/x)+"/"+String(d/x);
  }

  // The shared offset cancels in B-A. Intersect the scaled earlier
  // difference with the later one, allowing negative or zero differences.
  let lo = [0n,1n], hi = null;
  for (const [[a,A,c,C],[b,B,d,D]] of data) {
    for (const [s,r] of [[b-A,D-c], [a-B,C-d]]) {  // g*s <= r
      if (s > 0n) hi = min(hi,[r,s]);
      else if (s < 0n) lo = max(lo,[-r,-s]);
      else if (r < 0n) return null;
    }
  }
  if (hi !== null && (hi[0] <= 0n || lt(hi,lo))) return null;

  // For offset cap M, each wave [x,X,y,Y] requires
  // (y-M)/X <= g <= (Y+M)/x. Compare every lower with every upper
  // to find the smallest M, then intersect again at that exact value.
  const waves = data.flat();
  let m = [0n,1n];
  for (const [x,X,y,Y] of waves) {
    m = max(m,[lo[0]*x - Y*lo[1], lo[1]]);
    if (hi !== null) m = max(m,[y*hi[1] - hi[0]*X, hi[1]]);
    for (const [v,,,W] of waves) m = max(m,[y*v - W*X, X+v]);
  }
  const [n,d] = m;
  for (const [x,X,y,Y] of waves) {
    lo = max(lo,[y*d-n, X*d]);
    hi = min(hi,[Y*d+n, x*d]);
  }
  if (lo[0] <= 0n || lt(hi,lo)) throw new Error("Empty minimizing gain range.");
  return {minimum_uv:text([n*100n,d*minus*plus]), at_low:text(lo), at_high:text(hi)};
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = recordingFit;
  module.exports.recordingFit = recordingFit;
}
