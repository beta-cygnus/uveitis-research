// Use after fit.js. Local computation only, retaining no codes in the report.
function recordingAudit(text, offsetUv, errorPct, joint) {
  "use strict";
  if (joint===undefined) joint=null;
  const message = "Check the CSV, offset bound and error allowance.";
  const expect = ok => { if (!ok) throw new Error(message); };
  const digits = s => s.length > 0 && [...s].every(c => c >= "0" && c <= "9");
  const whole = (s,n) => s.length <= n && digits(s) && (s.length === 1 || s[0] !== "0");
  function decimal(value) {
    const s = Number.isSafeInteger(value) ? String(value) : value;
    expect(typeof s === "string" && s.length <= 13);
    const [left,right,extra] = s.split(".");
    expect(whole(left,6) && extra === undefined &&
           (right === undefined || (right.length <= 6 && digits(right))));
    return BigInt(left + (right || "").padEnd(6,"0"));
  }
  function reduced(n) {
    let x = n, y = 1000000n;
    while (y) [x,y] = [y,x%y];
    return x === 1000000n ? String(n/x) : String(n/x)+"/"+String(1000000n/x);
  }
  function code(s) {
    const letter = c => c >= "A" && c <= "Z";
    return s.length >= 1 && s.length <= 24 && letter(s[0]) &&
           [...s].every(c => letter(c) || digits(c) || c === "_" || c === "-");
  }

  const bound = decimal(offsetUv), pct = decimal(errorPct);
  expect(pct <= 50000000n);
  expect(typeof text === "string" && text.length <= 200000);
  for (let i=0; i<text.length; i++) expect(text.charCodeAt(i) <= 127);
  let csv = text.replaceAll("\r\n","\n");
  if (csv.endsWith("\n")) csv = csv.slice(0,-1);
  const lines = csv.split("\n",2050);
  expect(lines[0] === "animal,eye,visit,step,a_uv,b_uv,accepted" &&
         lines.length > 1 && lines.length <= 2049);
  const records = new Map(), visits = new Set(), steps = new Set();
  let fictional;
  for (let i=1; i<lines.length; i++) {
    const fields = lines[i].split(",",8);
    expect(fields.length === 7);
    const [animal,eye,visit,step,a,b,ok] = fields;
    expect(code(animal) && (eye === "L" || eye === "R") && whole(visit,4) &&
           whole(step,4) && step !== "0" && ok === "yes" && decimal(a)>0n && decimal(b)>0n);
    if (i === 1) fictional = animal.startsWith("DEMO_");
    expect(fictional === animal.startsWith("DEMO_"));
    const id = animal + "|" + eye;
    if (!records.has(id)) records.set(id,{animal, series:new Map()});
    const {series} = records.get(id);
    const key = visit + "|" + step;
    expect(!series.has(key));
    series.set(key,[a,b]);
    visits.add(visit);
    steps.add(step);
  }
  // Every row is unique in the product. Equal cardinality implies no missing links.
  expect(visits.has("0") && visits.size > 1 && steps.size <= 16 &&
         records.size*visits.size*steps.size === lines.length-1);
  const later = [...visits].filter(v => v !== "0").sort((x,y) => x-y);
  const levels = [...steps].sort((x,y) => x-y);

  const fit = typeof recordingFit === "function" ? recordingFit : require("./fit.js");
  const labels = ["gain_only","shift_within","shift_exceeds","incompatible"];
  const buckets = Object.fromEntries(["total",...labels].map(name =>
    [name,{comparisons:0,eyes:new Set(),animals:new Set()}]));
  const combined = {joint_fit:0, separate_only:0, separate_failure:0};
  if (joint!==null) expect(later.length<=3 && typeof joint==="function");
  let maximum = null;
  for (const [id,{animal,series}] of records) {
    let possible = true;
    for (const v of later) {
      const values = levels.map(s => [...series.get("0|"+s), ...series.get(v+"|"+s)]);
      // A new fit per comparison, including re-fitting the baseline.
      const result = fit(values,String(errorPct));
      let label = "incompatible";
      if (result !== null) {
        const value = result.minimum_uv;
        const [n,d=1n] = value.split("/").map(BigInt);
        if (maximum === null || n*maximum.d > maximum.n*d) maximum = {n,d,value};
        label = n === 0n ? "gain_only" : n*1000000n <= bound*d ? "shift_within" : "shift_exceeds";
      }
      if (label==="incompatible" || label==="shift_exceeds") possible = false;
      for (const key of ["total",label]) {
        buckets[key].comparisons++;
        buckets[key].eyes.add(id);
        buckets[key].animals.add(animal);
      }
    }
    if (joint!==null) {
      const row = v=>levels.map(s=>series.get(v+"|"+s));
      // A failed pair excludes a joint fit. With one follow-up or exact baseline,
      // the separate and joint predicates agree by construction.
      const ok = possible && (!pct || later.length===1 ||
        joint(row("0"),later.map(row),String(offsetUv),String(errorPct)));
      expect(typeof ok==="boolean" && (!ok || possible));
      if (!pct || later.length===1) expect(possible===ok);
      combined[ok ? "joint_fit" : possible ? "separate_only" : "separate_failure"]++;
    }
  }
  const counts = key => {
    const b = buckets[key];
    return {comparisons:b.comparisons, eyes:b.eyes.size, animals:b.animals.size};
  };
  return {...(joint!==null ? {combined} : {}), fictional, offset_uv:reduced(bound), error_pct:reduced(pct), steps:levels.length,
          later_visits:later.length, total:counts("total"),
          by_result:Object.fromEntries(labels.map(k=>[k,counts(k)])),
          max_finite_min_uv:maximum === null ? null : maximum.value};
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = recordingAudit;
  module.exports.recordingAudit = recordingAudit;
}
