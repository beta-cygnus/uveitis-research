// Optical proxy only. See ../planes/README.md for scope and non-commercial data credit.
function spatial(data, eye, layout) {
  "use strict";
  if (!Array.isArray(data) || typeof eye !== "string" ||
      !["136", "256", "376", "spaced"].includes(layout)) {
    throw new TypeError("Expected plane counts, eye key and a supported layout");
  }
  const rows = data.filter(r => r.mouse + r.eye === eye);
  const day = eye.startsWith("TX12-") ? 6 : eye.startsWith("TX13-") ? 7 : null;
  const a = rows.find(r => r.day === "0");
  const b = rows.find(r => r.day === String(day));
  if (!day || rows.length !== 2 || !a || !b || a.panel !== b.panel ||
      a.mouse !== b.mouse || a.eye !== b.eye || !["L", "R"].includes(a.eye)) {
    throw new Error("Expected two distinct visits of one eye");
  }
  const anchors = [136, 256, 376];
  const indices = layout === "spaced" ? anchors : [-1, 0, 1].map(d => Number(layout) + d);
  const other = [];
  for (let i = 56; i <= 456; i += 20) if (!anchors.includes(i)) other.push(i);

  function count(r, i) {
    const x = r["n" + i];
    if (typeof x !== "string" || !/^(0|[1-9][0-9]*)$/.test(x) ||
        Number(x) > Number.MAX_SAFE_INTEGER / 21) {
      throw new Error("Invalid optical count");
    }
    return Number(x);
  }
  const bad = new Set();
  for (const r of rows) {
    if (typeof r.flagged !== "string") throw new Error("Missing trace screen");
    for (const item of r.flagged.split(/\s+/).filter(Boolean)) {
      if (!/^[1-9][0-9]*$/.test(item) ||
          !(other.includes(+item) || anchors.some(c => Math.abs(c - item) <= 1))) {
        throw new Error("Invalid trace index");
      }
      bad.add(+item);
    }
  }
  const flagged = indices.concat(other).filter(i => bad.has(i)).length;
  const before = indices.map(i => count(a, i));
  const after = indices.map(i => count(b, i));
  const otherBefore = other.reduce((n, i) => n + count(a, i), 0);
  const otherAfter = other.reduce((n, i) => n + count(b, i), 0);
  const deltas = after.map((v, i) => v - before[i]);
  const total = deltas.reduce((n, v) => n + v, 0);
  const sign = Math.sign(total);
  const keeps = sign !== 0 && deltas.every(d => Math.sign(total - d) === sign);
  const opposite = sign * Math.sign(otherAfter - otherBefore) < 0;
  return {indices, before, after, otherBefore, otherAfter, day, flagged, keeps, opposite};
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = spatial;
  module.exports.spatial = spatial;
}
