// One fitted baseline per strength, one gain per later visit. All arithmetic
// on measured values and all certificate checks use exact integers.
function recordingJoint(base, later, offsetUv, errorPct) {
  "use strict";
  const check = ok => { if (!ok) throw new Error("Unverified fit. No conclusion."); };
  const valid = ok => { if (!ok) throw new RangeError("Check the joint profile and limits."); };
  const max = (a,b) => a > b ? a : b;
  const min = (a,b) => a < b ? a : b;
  function gcd(a,b) {
    if (b < 0n) b = -b;
    while (b) [a,b] = [b,a%b];
    return a;
  }
  function decimal(value) {
    valid(typeof value === "string" && value.length <= 13);
    const [a,b="",extra] = value.split(".");
    valid(a.length > 0 && a.length <= 6 && (a.length === 1 || a[0] !== "0") &&
          b.length <= 6 && !value.endsWith(".") && extra === undefined &&
          [...a+b].every(c => c >= "0" && c <= "9"));
    return BigInt(a + b.padEnd(6,"0"));
  }
  valid(Array.isArray(base) && base.length >= 1 && base.length <= 16 &&
        Array.isArray(later) && later.length >= 1 && later.length <= 3);
  const limit = x => decimal(Number.isSafeInteger(x) ? String(x) : x);
  const k = 100000000n, p = limit(errorPct);
  valid(2n*p <= k);
  // Scale [m/(1+e), m/(1-e)] and U by 10^6 (k-p)(k+p).
  const U = limit(offsetUv)*(k-p)*(k+p);
  const visits = [base,...later].map(v => {
    valid(Array.isArray(v) && v.length === base.length);
    return Array.from(v, pair => {
      valid(Array.isArray(pair) && pair.length === 2);
      const a = decimal(pair[0]), b = decimal(pair[1]);
      valid(a > 0n && b > 0n);
      return [a*k*(k-p), a*k*(k+p), b*k*(k-p), b*k*(k+p)];
    });
  });
  const n = later.length;

  // q_0=1, q_j=1/g_j. For each step, bound A,-A,B,-B,A-B,B-A.
  // Every combination of upper bounds whose forms sum to zero gives
  // a necessary inequality. A positive result is reconstructed below.
  const unique = new Map();
  for (let s=0; s<base.length; s++) {
    const bounds = visits.map((v,i) => {
      const [a,b,c,d] = v[s], u = i ? U : 0n;
      return [b+u, u-a, d+u, u-c, b-c, d-a];
    });
    for (const forms of [[0,1],[2,3],[4,5],[0,3,5],[1,2,4]]) {
      const row = Array(n+1).fill(0n);
      function expand(at) {
        if (at === forms.length) {
          if (row.every(x => x >= 0n)) return;
          const scale = row.reduce(gcd,0n);
          const reduced = row.map(x => x/scale);
          unique.set(reduced.join(","),reduced);
          return;
        }
        for (let i=0; i<=n; i++) {
          const v = bounds[i][forms[at]];
          row[i] += v;
          expand(at+1);
          row[i] -= v;
        }
      }
      expand(0);
    }
  }
  const rows = [...unique.values()].sort((a,b) => {
    for (let j=0; j<=n; j++) if (a[j] !== b[j]) return a[j] < b[j] ? -1 : 1;
    return 0;
  });

  // Feasibility simplex, smallest-index ties. Every dictionary row means
  // den[i]*basic[i] = tab[i][0] + sum_j tab[i][j+1]*free[j].
  const free = Array.from({length:n}, (_,j) => j);
  const vars = free.map(j => Array.from({length:n+1}, (_,i) => i===j+1 ? 1n : 0n)).concat(rows);
  const basic = rows.map((_,i) => n+i), den = rows.map(() => 1n);
  const tab = rows.slice();
  for (let pass=0; pass<256; pass++) {
    let r = -1;
    for (let i=0; i<tab.length; i++) {
      if (tab[i][0] < 0n && (r < 0 || basic[i] < basic[r])) r = i;
    }
    if (r < 0) {
      // Common integer denominator w[0], storing q_i=w[i]/w[0].
      const w = Array(n+1).fill(0n);
      w[0] = 1n;
      for (let i=0; i<tab.length; i++) if (basic[i] < n) w[0] *= den[i];
      for (let i=0; i<tab.length; i++) if (basic[i] < n)
        w[basic[i]+1] = tab[i][0]*(w[0]/den[i]);
      check(w.every(x => x > 0n));
      for (const v of vars) check(v.reduce((sum,x,i) => sum+x*w[i],0n) >= 0n);
      reconstruct(w);
      return true;
    }
    const row = tab[r];
    let j = -1;
    for (let i=0; i<n; i++) if (row[i+1] > 0n && (j < 0 || free[i] < free[j])) j = i;
    if (j < 0) {
      // The indicated nonnegative combination of original variables and
      // slacks must equal a strictly negative constant. Check the identity.
      check(den[r] > 0n && row[0] < 0n && row.slice(1).every(x => x <= 0n));
      for (let h=0; h<=n; h++) {
        let cert = den[r]*vars[basic[r]][h];
        for (let i=0; i<n; i++) cert -= row[i+1]*vars[free[i]][h];
        check(cert === (h ? 0n : row[0]));
      }
      return false;
    }
    const pivot = row[j+1], out = row.map(x => -x);
    out[j+1] = den[r];
    for (let i=0; i<tab.length; i++) {
      const scale = tab[i][j+1];
      if (i === r || scale === 0n) continue;
      const updated = tab[i].map((a,h) => (h === j+1 ? 0n : pivot*a)+scale*out[h]);
      const divisor = updated.reduce(gcd,den[i]*pivot);
      tab[i] = updated.map(x => x/divisor);
      den[i] = den[i]*pivot/divisor;
    }
    tab[r] = out;
    den[r] = pivot;
    [basic[r],free[j]] = [free[j],basic[r]];
  }
  throw new Error("Joint pivot limit reached. No conclusion.");

  function reconstruct(w) {
    for (let s=0; s<base.length; s++) {
      let [al,ah,bl,bh] = visits[0][s].map(x => x*w[0]);
      let dl = al-bh, dh = ah-bl;
      for (let i=1; i<=n; i++) {
        const [a,b,c,d] = visits[i][s], q = w[i];
        al = max(al,q*(a-U)); ah = min(ah,q*(b+U));
        bl = max(bl,q*(c-U)); bh = min(bh,q*(d+U));
        dl = max(dl,q*(a-d)); dh = min(dh,q*(b-c));
      }
      const A = max(al,bl+dl), B = max(bl,A-dh);
      check(0n < al && al <= A && A <= ah && 0n < bl && bl <= B && B <= bh &&
            dl <= A-B && A-B <= dh);
      for (let i=1; i<=n; i++) {
        const [a,b,c,d] = visits[i][s], q = w[i];
        const u = max(-U*q,max(a*q-A,c*q-B));
        check(-U*q <= u && u <= U*q && a*q <= A+u && A+u <= b*q &&
              c*q <= B+u && B+u <= d*q);
      }
    }
  }
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = recordingJoint;
  module.exports.recordingJoint = recordingJoint;
}
