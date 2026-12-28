/* Offline one-window-v2 calculations. Inputs stay in memory. Only aggregates leave report(). */
const WindowReport = (() => {
  "use strict";
  const SPEC = {
    roster: "study,animal,eye",
    scores: "study,animal,eye,day,scan,vitreous,disc,vessel,tissue,structure",
    views: "study,animal,eye,day,scan,region,visibility,reason,masked,reader_a,reader_b",
    erg: "study,animal,eye,day,trace,endpoint,amplitude_uv,quality"
  };
  const DOMAINS = ["disc", "vessel", "tissue", "structure"];
  const VIEWS = ["missing", "mismatched_scan", "lost", "unmatched_field",
                 "partial_to_clear", "clear_to_partial", "both_partial", "clear"];
  const READERS = ["not_comparable", "unmasked", "incomplete", "both_rise", "split", "neither"];
  const ERG = ["missing", "other_endpoint", "poor", "quality_unknown", "nonrecordable", "zero_baseline", "drop", "no_drop"];
  const GROUPS = ["fall", "other", "unknown"];
  const DIRECTIONS = ["lower", "stable", "higher", "unknown"];
  const REASONS = ["media", "detachment", "technical", "unknown"];
  const MAX_EYES = 25000, MAX_BYTES = 6000000;

  class Problem extends Error {}
  function check(ok, message) {
    if (!ok) throw new Problem(message);
  }
  const token = x => typeof x === "string" && /^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$/.test(x);
  const day = x => typeof x === "string" && /^(0|[1-9][0-9]{0,5})$/.test(x);
  const grade = (x, cap) => x === "" || (/^[0-9]$/.test(x) && Number(x) <= cap);

  function validate(name, row, loc) {
    check(token(row.study) && token(row.animal) && ["L", "R"].includes(row.eye), loc+"invalid eye key.");
    if (name === "roster") return;
    check(day(row.day), loc+"invalid day.");
    if (name === "scores") {
      check(grade(row.vitreous, 4) && DOMAINS.every(k => grade(row[k], 5)), loc+"invalid grade.");
      check(token(row.scan) || (!row.scan && DOMAINS.every(k => !row[k])),
            loc+"missing or malformed fundus image key.");
    } else if (name === "views") {
      check(token(row.scan) && (token(row.region) || row.region === ""), loc+"invalid image or field key.");
      const {visibility, reason, masked, reader_a, reader_b} = row;
      check((visibility === "clear" && reason === "none") ||
            (["partial", "lost"].includes(visibility) && REASONS.includes(reason)),
            loc+"inconsistent visibility and reason.");
      check(["yes", "no", "unknown"].includes(masked) && grade(reader_a, 4) && grade(reader_b, 4),
            loc+"invalid reader fields.");
      check(visibility !== "lost" || (!reader_a && !reader_b), loc+"lost view cannot have a reread grade.");
    } else {
      const state = row.recordability ?? "measured";
      const number = /^(0|[1-9][0-9]{0,7})(\.[0-9]{1,6})?$/.test(row.amplitude_uv);
      check(token(row.trace) && token(row.endpoint) && ["good","poor","unknown"].includes(row.quality)
            && ((state === "measured" && number) || (state === "nonrecordable" && row.amplitude_uv === "") ||
                (state === "unavailable" && row.amplitude_uv === "" && row.quality !== "good")),
            loc+"invalid recording.");
    }
  }

  function load(files, days) {
    check(Array.isArray(days) && days.length === 2 && day(days[0]) && day(days[1]) &&
          Number(days[0]) < Number(days[1]), "Specify two consecutive scheduled days in increasing order.");
    check(files && typeof files === "object", "Supply local file contents.");
    const roster = new Set();
    const tables = {scores: new Map(), views: new Map(), erg: new Map()};
    const seen = {trace: new Map(), scan: new Map()};
    let study;
    for (const [name, spec] of Object.entries(SPEC)) {
      const present = Object.prototype.hasOwnProperty.call(files, name);
      if (!present && (name === "erg" || name === "views")) continue;
      check(present && typeof files[name] === "string", name+" needs an ordinary CSV file.");
      let raw = files[name];
      check(raw.length <= MAX_BYTES, name+" file too large.");
      raw = raw.replace(/\r\n/g, "\n");
      check(!/[^\x00-\x7f]|\r/.test(raw), name+" requires ASCII and ordinary line endings.");
      if (raw.endsWith("\n")) raw = raw.slice(0, -1);
      const lines = raw.split("\n", 2*MAX_EYES+2);
      const header = name === "erg" && lines[0] === spec+",recordability" ? lines[0] : spec;
      check(lines[0] === header, name+" header mismatch.");
      const keys = header.split(",");
      check(lines.length <= 2*MAX_EYES+1, name+" row limit exceeded.");
      for (let i=1; i<lines.length; i++) {
        const loc = name+" row "+(i+1)+" ";
        const values = lines[i].split(",", keys.length+1);
        check(values.length === keys.length, loc+"field count.");
        const row = Object.create(null);
        keys.forEach((key, j) => { row[key] = values[j]; });
        validate(name, row, loc);
        if (study === undefined) study = row.study;
        check(row.study === study, loc+"mixed studies.");
        const key = row.animal+","+row.eye;
        if (name === "roster") {
          check(!roster.has(key), loc+"duplicate eye.");
          roster.add(key);
          continue;
        }
        check(roster.has(key) && days.includes(row.day), loc+"outside roster or schedule.");
        const slot = key+","+row.day;
        check(!tables[name].has(slot), loc+"duplicate eye and visit.");
        for (const k of ["trace", "scan"]) {
          const id = row[k];
          if (!id) continue;
          check(!seen[k].has(id) || seen[k].get(id) === slot, loc+"acquisition reused across eyes or dates.");
          seen[k].set(id, slot);
        }
        tables[name].set(slot, row);
      }
      if (name === "roster") check(roster.size && roster.size <= MAX_EYES,
                                   "Provide a nonempty eligible eye roster within the limit.");
    }
    return {roster, tables};
  }

  const measured = (pair, k) => pair.every(r => r && r[k] && r[k] !== "5");
  const delta = (pair, k) => Number(pair[1][k])-Number(pair[0][k]);
  function trend(pair, keys) {
    if (!keys.every(k => measured(pair, k))) return "unknown";
    const d = keys.reduce((a, k) => a + delta(pair, k), 0);
    return d < 0 ? "lower" : d > 0 ? "higher" : "stable";
  }
  function field(scores, views) {
    if (!views.every(Boolean) || !scores.every(x => x && x.scan)) return "missing";
    if (views.some((v, i) => v.scan !== scores[i].scan)) return "mismatched_scan";
    const [a, b] = views;
    if (views.some(x => x.visibility === "lost")) return "lost";
    if (!a.region || a.region !== b.region) return "unmatched_field";
    if (a.visibility === b.visibility) return a.visibility === "clear" ? "clear" : "both_partial";
    return a.visibility === "clear" ? "clear_to_partial" : "partial_to_clear";
  }
  function comparisonView(views, state) {
    // Even a "lost" field must be matched by region. Reader eligibility stays separate.
    if (state === "missing" || state === "mismatched_scan") return null;
    const [a, b] = views;
    if (!a.region || a.region !== b.region) return null;
    if (state === "clear") return "clear";
    if (a.visibility === "clear") return "clear_to_impaired";
    if (b.visibility === "clear") return "impaired_to_clear";
    return null;
  }
  function readers(views, view, rise) {
    if (view !== "clear") return "not_comparable";
    if (views.some(x => x.masked !== "yes")) return "unmasked";
    const keys = ["reader_a", "reader_b"];
    if (!keys.every(k => measured(views, k))) return "incomplete";
    return ["neither", "split", "both_rise"][keys.filter(k => delta(views, k) >= rise).length];
  }
  function response(erg, endpoint, pct) {
    if (!erg.every(Boolean)) return "missing";
    if (erg.some(x => x.endpoint !== endpoint)) return "other_endpoint";
    if (erg.some(x => x.quality === "poor")) return "poor";
    if (erg.some(x => x.quality === "unknown")) return "quality_unknown";
    if (erg.some(x => x.recordability === "nonrecordable")) return "nonrecordable";
    const [a, b] = erg.map(x => {
      const [whole, part=""] = x.amplitude_uv.split(".");
      return BigInt(whole+part.padEnd(6, "0"));
    });
    if (a === 0n) return "zero_baseline";
    return 100n*b <= BigInt(100-pct)*a ? "drop" : "no_drop";
  }
  function both(x, y) {
    if (x === false || y === false) return false;
    return x === null || y === null ? null : true;
  }
  function classify(key, tables, days, endpoint, rules) {
    const pair = t => days.map(d => t.get(key+","+d));
    const scores = pair(tables.scores), views = pair(tables.views), erg = pair(tables.erg);
    const v = !measured(scores, "vitreous") ? "unknown" :
      delta(scores, "vitreous") <= -rules.v_drop ? "fall" : "other";
    const rise = measured(scores, "structure") ? delta(scores, "structure") >= rules.s_rise : null;
    const view = field(scores, views), reader = readers(views, view, rules.s_rise);
    const recording = response(erg, endpoint, rules.erg_drop);
    let agreed = reader === "both_rise" ? true : ["split", "neither"].includes(reader) ? false : null;
    // A clear, masked, complete negative pair rules out agreement even if the other reader is missing.
    if (reader === "incomplete" && ["reader_a", "reader_b"].some(
        k => measured(views, k) && delta(views, k) < rules.s_rise)) agreed = false;
    const drop = recording === "drop" ? true : recording === "no_drop" ? false : null;
    const corroborated = both(rise, agreed);
    return {
      animal:key.split(",")[0], v, view, comparisonView:comparisonView(views, view),
      reader, recording, rise, corroborated, joint:both(corroborated, drop),
      total:trend(scores, DOMAINS), without_s:trend(scores, DOMAINS.slice(0, 3)),
      source_lost:scores.some(r => r && DOMAINS.some(k => r[k] === "5")),
      view_loss:views.some(r => r && r.visibility === "lost"),
      reasons:views.filter(r => r && r.visibility !== "clear").map(r => r.reason)
    };
  }

  const object = (keys, fn) => Object.fromEntries(keys.map(k => [k, fn(k)]));
  function count(rows, choose) {
    let n = 0;
    const animals = new Set();
    for (const row of rows) {
      if (choose && !choose(row)) continue;
      animals.add(row.animal);
      n++;
    }
    return [n, animals.size];
  }
  const tally = (rows, key, choices) => object(choices, val => count(rows, r => r[key] === val));
  const flags = (rows, key) => ({yes:count(rows, r => r[key] === true),
                                no:count(rows, r => r[key] === false),
                                unresolved:count(rows, r => r[key] === null)});
  function group(rows) {
    return {
      roster:count(rows), recorded_rise:flags(rows, "rise"),
      clear_structural:flags(rows.filter(r => r.view === "clear"),"rise"),
      views:tally(rows, "view", VIEWS), readers:tally(rows, "reader", READERS),
      on_recorded_rise:tally(rows.filter(r => r.rise), "reader", READERS),
      corroboration:flags(rows, "corroborated"), recordings:tally(rows, "recording", ERG),
      recording_on_corroborated:tally(rows.filter(r => r.corroborated), "recording", ERG),
      corroborated_and_erg_drop:flags(rows, "joint")
    };
  }
  function bySum(rows, key) {
    return object(DIRECTIONS, dir => {
      const block = rows.filter(r => r[key] === dir);
      const rises = block.filter(r => r.rise);
      const fields = {};
      for (const kind of ["clear", "impaired_to_clear", "clear_to_impaired"]) {
        const pairs = block.filter(r => r.comparisonView === kind);
        fields[kind+"_pairs"] = count(pairs);
        fields[kind+"_structural_pairs"] = count(pairs, r => r.rise !== null);
        fields[kind+"_rises"] = count(pairs, r => r.rise === true);
      }
      return {
        roster:count(block), recorded_rise:count(rises), ...fields,
        by_reader:tally(rises, "reader", READERS),
        corroborated:count(rises, r => r.corroborated),
        also_v_fall:count(block, r => r.corroborated && r.v === "fall"),
        qualified_on_v:count(block, r => r.corroborated && r.v === "fall" && ["drop","no_drop"].includes(r.recording)),
        all_three:count(block, r => r.joint && r.v === "fall")
      };
    });
  }
  // Exact arithmetic, including comparisons of differences with different denominators.
  function fraction([num, den]) {
    let a = num < 0n ? -num : num, b = den;
    while (b) [a, b] = [b, a%b];
    return den === a ? String(num/a) : String(num/a)+"/"+String(den/a);
  }
  const less = (x, y) => x[0]*y[1] < y[0]*x[1];
  function contrast(rows) {
    const vec = () => ({fall:[0,0,0], other:[0,0,0]});
    const all = vec(), animals = new Map();
    for (const r of rows) {
      if (!animals.has(r.animal)) animals.set(r.animal, vec());
      if (r.v === "unknown") continue;
      for (const c of [all[r.v], animals.get(r.animal)[r.v]]) {
        c[0]++;
        if (r.corroborated === true) c[1]++;
        if (r.corroborated !== false) c[2]++;
      }
    }
    function limits(skip) {
      const [p, q] = ["fall", "other"].map(g => all[g].map((x,i) => BigInt(x-skip[g][i])));
      if (!p[0] || !q[0]) return null;
      const den = p[0]*q[0];
      return [[p[1]*q[0]-p[0]*q[2], den], [p[2]*q[0]-p[0]*q[1], den]];
    }
    const diff = limits(vec());
    let lo = null, hi = null, missing = 0;
    for (const skip of animals.values()) {
      const d = limits(skip);
      if (!d) { missing++; continue; }
      if (!lo || less(d[0], lo)) lo = d[0];
      if (!hi || less(hi, d[1])) hi = d[1];
    }
    const result = {risk_difference:diff && diff.map(fraction), omit_animal_total:animals.size,
                    omit_animal_unavailable:missing, omit_animal_envelope:lo && [fraction(lo), fraction(hi)]};
    for (const [g, [n, min_yes, max_yes]] of Object.entries(all)) {
      const rate = k => n ? fraction([BigInt(k), BigInt(n)]) : null;
      result[g] = {n, min_yes, max_yes, lower:rate(min_yes), upper:rate(max_yes)};
    }
    return result;
  }

  function report(files, days, endpoint, v_drop=1, s_rise=1, erg_drop=20) {
    try {
      check(token(endpoint), "Supply a single valid ERG endpoint code.");
      for (const [x, cap] of [[v_drop, 4], [s_rise, 4], [erg_drop, 100]]) {
        check(Number.isInteger(x) && x >= 1 && x <= cap, "Invalid change threshold.");
      }
      const rules = {v_drop, s_rise, erg_drop};
      const {roster, tables} = load(files, days);
      check(endpoint !== "NONE" || tables.erg.size === 0,
            "Choose an ERG endpoint. NONE is only for archives without ERG rows.");
      const rows = Array.from(roster, key => classify(key, tables, days, endpoint, rules));
      const kinds = Object.keys(tables);
      const trace_status = days.map(() => object(["measured","nonrecordable","unavailable"],
          () => ({good:0, poor:0, unknown:0})));
      for (const row of tables.erg.values()) {
        trace_status[days.indexOf(row.day)][row.recordability ?? "measured"][row.quality]++;
      }
      return {
        schema:"one-window-v2", days:days.map(Number), trace_status, rules, roster:count(rows),
        source_rows:object(kinds, k => tables[k].size),
        absent_rows:object(kinds, k => 2*roster.size-tables[k].size),
        source_code_5:count(rows, r => r.source_lost), independent_view_loss:count(rows, r => r.view_loss),
        impaired_reasons:object(REASONS, k => count(rows, r => r.reasons.includes(k))),
        fundus:bySum(rows, "total"), without_structure:bySum(rows, "without_s"),
        vitreous:object(GROUPS, v => group(rows.filter(r => r.v === v))),
        sensitivity:contrast(rows)
      };
    } catch (err) {
      if (err instanceof Problem) throw err;
      throw new Error("Could not evaluate the supplied records.");
    }
  }

  return {report};
})();
if (typeof module !== "undefined" && module.exports) module.exports = WindowReport;
