// Envelope across both chart readings for one fixed omission rule.
// Voltage guarantees use any persistent deficit, independently of the margin.
function omission(data, series, pixels, band, weeks, margin, referenceGap) {
  "use strict";
  function numeric(x) {
    if (typeof x === "string" && /^\d+(?:\.\d+)?$/.test(x)) x = Number(x);
    if (!Number.isFinite(x) || x < 0) throw new RangeError("Expected a finite nonnegative value.");
    return x;
  }
  if (!Array.isArray(data)) throw new TypeError("Expected chart readings.");
  pixels = numeric(pixels);
  band = numeric(band);
  margin = numeric(margin);
  const gap = numeric(referenceGap);
  if (!["Reg-2.3", "Vit_D-15"].includes(series) || ![0,1,2,3,4].includes(pixels) ||
      ![3,4,5,6].includes(band) || !["8+12","8+10+12"].includes(weeks) ||
      ![0,25,50].includes(margin)) throw new RangeError("Unknown chart setting.");
  const rows = data.filter(r => r.series === series && r.weeks === weeks &&
    numeric(r.pixels) === pixels && numeric(r.band_um) === band && numeric(r.loss_uv) === margin);
  const ids = new Set(rows.map(r => numeric(r.reading)));
  if (rows.length !== 2 || !ids.has(1) || !ids.has(2))
    throw new RangeError("Expected one of each chart reading.");

  function count(x) {
    const n = numeric(x);
    if (!Number.isInteger(n) || n > 10) throw new RangeError("Invalid eye count.");
    return n;
  }
  function interval(key) {
    const pairs = rows.map(r => [count(r[key + "_min"]), count(r[key + "_max"])]);
    if (pairs.some(([lo, hi]) => lo > hi)) throw new RangeError("Reversed count bounds.");
    return [Math.min(...pairs.map(p => p[0])), Math.max(...pairs.map(p => p[1]))];
  }
  const strength = Math.min(...rows.map(r => numeric(r.guaranteed_one_uv)));
  // Avoid cancellation when the gap and the table both use hundredths of a µV.
  const own = gap >= 2 * strength ? 0 :
    Number(gap.toFixed(2)) === gap && Number(strength.toFixed(2)) === strength
      ? (2 * Math.round(100 * strength) - Math.round(100 * gap)) / 200
      : strength - gap / 2;
  return {
    inBand: interval("in_band"), persistent: interval("persistent"), omitted: interval("skipped"),
    oneLost: Math.min(...rows.map(r => count(r.one_link_lost_min))),
    strength, guaranteedOwn: Math.max(0, own), perReading: rows.length
  };
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = omission;
  module.exports.omission = omission;
}
