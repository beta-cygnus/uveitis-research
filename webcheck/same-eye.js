/* Offline aggregate-only mirrors of archive.py, linked.py, persist.py and missing.py. */
(function () {
  "use strict";
  const header = "animal,eye,visit,vitreous,structure,visibility,reason,erg,erg_quality";
  const visitKeys = ("clear partial ungradable missing v_blank s_blank erg_good erg_poor " +
    "erg_missing erg_zero reason_none reason_whiteout reason_detachment reason_technical " +
    "reason_unknown reason_absent").split(" ");
  const intervalKeys = ("scheduled imaging_missing ungradable v_blank paired v_drop s_rise both " +
    "erg_missing erg_poor erg_zero assessable erg_drop both_assessable joint " +
    "both_unknown joint_upper").split(" ");
  const strata = ["clear", "partial", "improved", "worsened", "unavailable"];
  const reasons = ["whiteout", "detachment", "technical", "unknown"];

  function fail(message) {
    throw new Error(message);
  }

  function uint(token) {
    return typeof token === "string" && token.length <= 6 &&
      /^(0|[1-9][0-9]{0,5})$/.test(token) && String(Number(token)) === token;
  }

  function threshold(token, max, min = 1) {
    const n = uint(token) ? Number(token) : token;
    if (!Number.isInteger(n) || n < min || n > max) {
      fail("Threshold must be an integer from " + min + " to " + max + ".");
    }
    return n;
  }

  function parseSchedule(spec) {
    if (typeof spec !== "string" || spec.length > 895) fail("Invalid schedule length.");
    const parts = spec.split(",");
    if (parts.length < 2 || parts.length > 128 || !parts.every(uint)) {
      fail("Use 2 to 128 comma-separated visits from 0 to 999999 without leading zeros.");
    }
    const times = parts.map(Number);
    if (times.some((n, i) => i && n <= times[i - 1])) {
      fail("Scheduled visits must be strictly increasing.");
    }
    return times;
  }

  function parse(text, schedule) {
    if (typeof text !== "string" || text.length > 5000000 || /[^\x21-\x7e\r\n]/.test(text)) {
      fail("Use plain ASCII without spaces, at most 5,000,000 bytes.");
    }
    // Keep at most 50,001 lines. Avoid splitting huge malformed inputs.
    const animals = new Map();
    const allowed = new Set(schedule);
    let line = 0, start = 0, eyes = 0;
    while (start < text.length) {
      let end = text.indexOf("\n", start);
      const terminated = end >= 0;
      if (!terminated) end = text.length;
      const stop = terminated && text[end - 1] === "\r" ? end - 1 : end;
      line++;
      const reject = message => fail("Row " + line + ". " + message);
      if (line > 50001) fail("Use at most 50,000 data rows.");
      if (stop - start > 128) reject("Row exceeds the allowed field sizes.");
      const raw = text.slice(start, stop);
      start = end + 1;
      if (raw.includes("\r")) reject("Use LF or CRLF line endings.");
      if (line === 1) {
        if (raw !== header) fail("Use the exact nine-column header.");
        continue;
      }
      const fields = raw.split(",");
      if (fields.length !== 9) reject("Expected nine fields.");
      const [animal, eye, day, v, s, view, reason, amp, quality] = fields;
      if (!/^[A-Za-z0-9][A-Za-z0-9_-]{0,31}$/.test(animal)) reject("Invalid pseudonym.");
      if (eye !== "L" && eye !== "R") reject("Eye must be L or R.");
      if (!uint(day) || !allowed.has(Number(day))) reject("Check visit and schedule.");
      if (!/^[0-4]?$/.test(v) || !/^[0-4]?$/.test(s)) {
        reject("Expected a 0-4 grade or blank. Review lost views separately.");
      }
      const valid = (view === "clear" && s !== "" && reason === "none") ||
        (view === "partial" && s !== "" && reasons.includes(reason)) ||
        (view === "ungradable" && s === "" && reasons.includes(reason)) ||
        (view === "missing" && v === "" && s === "" && reason === "absent");
      if (!valid) reject("Visibility, reason or grade fields are inconsistent.");
      let erg = null;
      if (quality === "missing" && amp === "") {
        erg = null;
      } else if ((quality === "good" || quality === "poor") &&
                 /^[0-9]{1,8}(?:\.[0-9]{1,6})?$/.test(amp)) {
        const [whole, fraction = ""] = amp.split(".");
        erg = BigInt(whole + fraction.padEnd(6, "0"));
      } else {
        reject("Check ERG amplitude and quality.");
      }
      if (!animals.has(animal)) animals.set(animal, new Map());
      const sides = animals.get(animal);
      if (!sides.has(eye)) {
        eyes++;
        sides.set(eye, new Map());
      }
      const timeline = sides.get(eye);
      const t = Number(day);
      if (timeline.has(t)) reject("Repeated eye and visit.");
      timeline.set(t, {v: v === "" ? null : Number(v), s: s === "" ? null : Number(s),
        view, reason, erg, quality});
    }
    if (!eyes) fail("Expected a header and at least one data row.");
    if (eyes * schedule.length !== line - 1) {
      fail("A scheduled row is absent. Supply explicit missing records for each eye.");
    }
    return {animals, eyes};
  }

  function counts(keys = intervalKeys) {
    const data = {}, previous = new Map();
    for (const key of keys) data[key] = [0, 0];
    return {
      data,
      add(animal, tags) {
        for (const tag of tags) {
          data[tag][0]++;
          if (animal !== previous.get(tag)) {
            data[tag][1]++;
            previous.set(tag, animal);
          }
        }
      }
    };
  }

  function visits(x) {
    const out = [x.view, "reason_" + x.reason, "erg_" + x.quality];
    if (x.v === null) out.push("v_blank");
    if (x.s === null) out.push("s_blank");
    if (x.erg === 0n) out.push("erg_zero");
    return out;
  }

  function stratum(x, y) {
    if (x.s === null || y.s === null) return "unavailable";
    if (x.view === y.view) return x.view;
    return y.view === "clear" ? "improved" : "worsened";
  }

  function events(x, y, vDrop, sRise, ergDrop) {
    if (x.view === "missing" || y.view === "missing") return ["scheduled", "imaging_missing"];
    if (x.s === null || y.s === null) return ["scheduled", "ungradable"];
    if (x.v === null || y.v === null) return ["scheduled", "v_blank"];
    const tags = ["scheduled", "paired"];
    const v = x.v - y.v >= vDrop;
    const s = y.s - x.s >= sRise;
    if (v) tags.push("v_drop");
    if (s) tags.push("s_rise");
    if (v && s) tags.push("both");
    if (x.quality === "missing" || y.quality === "missing") {
      tags.push("erg_missing");
    } else if (x.quality === "poor" || y.quality === "poor") {
      tags.push("erg_poor");
    } else if (x.erg === 0n) {
      tags.push("erg_zero");
    } else {
      tags.push("assessable");
      if (v && s) tags.push("both_assessable");
      if (100n * (x.erg - y.erg) >= ergDrop * x.erg) {
        tags.push("erg_drop");
        if (v && s) tags.push("joint", "joint_upper");
      }
      return tags;
    }
    if (v && s) tags.push("both_unknown", "joint_upper");
    return tags;
  }

  window.sameEyeAudit = function sameEyeAudit(text, scheduleStr, vDrop, sRise, ergDrop) {
    const v = threshold(vDrop, 4), s = threshold(sRise, 4), e = threshold(ergDrop, 100);
    const percent = BigInt(e);
    const schedule = parseSchedule(scheduleStr);
    const {animals, eyes} = parse(text, schedule);
    const byVisit = counts(visitKeys), all = counts();
    const intervals = schedule.slice(1).map(() => counts());
    const groups = new Map(strata.map(name => [name, counts()]));
    const windowKeys = [...intervalKeys, "no_v_drop", "s_rise_no_v_drop"];
    const cells = intervals.map(() => new Map(strata.map(name => [name, counts(windowKeys)])));
    for (const [animal, sides] of animals) {
      for (const timeline of sides.values()) {
        const ordered = schedule.map(t => timeline.get(t));
        for (const x of ordered) byVisit.add(animal, visits(x));
        for (let i = 0; i < ordered.length - 1; i++) {
          const x = ordered[i], y = ordered[i + 1];
          const result = events(x, y, v, s, percent);
          all.add(animal, result);
          intervals[i].add(animal, result);
          const view = stratum(x, y);
          groups.get(view).add(animal, result);
          // Add comparator tags only to this cross-tabulation, after the original margins.
          if (result.includes("paired") && !result.includes("v_drop")) {
            result.push("no_v_drop");
            if (result.includes("s_rise")) result.push("s_rise_no_v_drop");
          }
          cells[i].get(view).add(animal, result);
        }
      }
    }
    return {
      schema: "same-eye-v1", schedule, thresholds: {v_drop: v, s_rise: s, erg_drop: e},
      animals: animals.size, eyes, rows: eyes * schedule.length, visits: byVisit.data,
      all: all.data,
      by_interval: intervals.map((x, i) => ({
        start: schedule[i], end: schedule[i + 1], counts: x.data
      })),
      by_visibility: Object.fromEntries(strata.map(name => [name, groups.get(name).data])),
      by_window_view: cells.map((group, i) => ({
        start: schedule[i], end: schedule[i + 1],
        by_visibility: Object.fromEntries(strata.map(name => [name, group.get(name).data]))
      }))
    };
  };

  const objectives = ["any_rise", "retained_rise", "with_erg_drop", "retained_with_erg_drop"];
  const nextKeys = ("clear_both no_next eligible next_missing next_ungradable next_partial " +
    "next_clear retained below retained_upper retained_assessable retained_joint retained_unknown").split(" ");

  function grades(x, hidden, reader) {
    if (x.s === null) return [null];
    const first = Math.max(0, x.s - reader);
    const last = Math.min(4, x.s + reader + (x.view === "partial" ? hidden : 0));
    return Array.from({length: last - first + 1}, (_, i) => first + i);
  }

  function optimize(seq, choices, include, rise) {
    // A visit has a single grade shared by both adjacent intervals. At each final
    // grade keep the least count, least changes at that count, and greatest count.
    let states = choices[0].map(g => [g, 0, Number(g !== seq[0].s), 0]);
    for (let i = 1; i < seq.length; i++) {
      states = choices[i].map(g => {
        let low = Infinity, cost = Infinity, high = -1;
        const changed = Number(g !== seq[i].s);
        for (const [prev, min, edits, max] of states) {
          const hit = Number(include[i - 1] && g - prev >= rise);
          if (min + hit < low || (min + hit === low && edits + changed < cost)) {
            low = min + hit;
            cost = edits + changed;
          }
          high = Math.max(high, max + hit);
        }
        return [g, low, cost, high];
      });
    }
    const low = Math.min(...states.map(x => x[1]));
    const cost = Math.min(...states.filter(x => x[1] === low).map(x => x[2]));
    return [low, cost, Math.max(...states.map(x => x[3]))];
  }

  window.sameEyeUncertainty = function sameEyeUncertainty(text, scheduleStr, vDrop, sRise, ergDrop, hidden, reader) {
    const v = threshold(vDrop, 4), s = threshold(sRise, 4), e = threshold(ergDrop, 100);
    hidden = threshold(hidden, 4, 0);
    reader = threshold(reader, 4, 0);
    const percent = BigInt(e);
    const schedule = parseSchedule(scheduleStr);
    const {animals, eyes} = parse(text, schedule);
    const totals = {};
    for (const name of objectives) {
      totals[name] = {eligible: 0, recorded: 0, min_windows: 0, max_windows: 0,
        min_changed_at_min: 0, min_eyes: 0, max_eyes: 0, min_animals: 0, max_animals: 0};
    }
    for (const sides of animals.values()) {
      const required = new Set(), possible = new Set();
      for (const timeline of sides.values()) {
        const seq = schedule.map(t => timeline.get(t));
        const choices = seq.map(x => grades(x, hidden, reader));
        const flags = seq.slice(1).map((y, i) => events(seq[i], y, v, s, percent));
        objectives.forEach((name, j) => {
          const use = flags.map(f => f.includes("v_drop") &&
            (j % 2 === 0 || f.includes("both")) && (j < 2 || f.includes("erg_drop")));
          if (!use.some(Boolean)) return;
          const m = totals[name];
          for (let i = 0; i < use.length; i++) {
            if (use[i]) {
              m.eligible++;
              if (flags[i].includes("both")) m.recorded++;
            }
          }
          const [lo, changes, hi] = optimize(seq, choices, use, s);
          m.min_changed_at_min += changes;
          m.min_windows += lo;
          m.max_windows += hi;
          if (lo > 0) { m.min_eyes++; required.add(name); }
          if (hi > 0) { m.max_eyes++; possible.add(name); }
        });
      }
      for (const name of required) totals[name].min_animals++;
      for (const name of possible) totals[name].max_animals++;
    }
    return {schema: "same-eye-uncertainty-v1", schedule,
      thresholds: {v_drop: v, s_rise: s, erg_drop: e}, hidden, reader,
      animals: animals.size, eyes, rows: eyes * schedule.length, counts: totals};
  };

  function nextTags(x, y, z, v, s, percent) {
    if (stratum(x, y) !== "clear") return [];
    const flags = events(x, y, v, s, percent);
    if (!flags.includes("both")) return [];
    const tags = ["clear_both"];
    if (z === undefined) return tags.concat("no_next");
    tags.push("eligible", "next_" + z.view);
    if (z.view !== "clear") return tags.concat("retained_upper");
    if (z.s - x.s < s) return tags.concat("below");
    tags.push("retained", "retained_upper",
      flags.includes("both_assessable") ? "retained_assessable" : "retained_unknown");
    if (flags.includes("joint")) tags.push("retained_joint");
    return tags;
  }

  window.sameEyePersistence = function sameEyePersistence(text, scheduleStr, vDrop, sRise, ergDrop) {
    const v = threshold(vDrop, 4), s = threshold(sRise, 4), e = threshold(ergDrop, 100);
    const percent = BigInt(e);
    const schedule = parseSchedule(scheduleStr);
    const {animals, eyes} = parse(text, schedule);
    const all = counts(nextKeys);
    const intervals = schedule.slice(1).map(() => counts(nextKeys));
    for (const [animal, sides] of animals) {
      for (const timeline of sides.values()) {
        const seq = schedule.map(t => timeline.get(t));
        for (let i = 0; i < intervals.length; i++) {
          const keys = nextTags(seq[i], seq[i + 1], seq[i + 2], v, s, percent);
          all.add(animal, keys);
          intervals[i].add(animal, keys);
        }
      }
    }
    return {schema: "same-eye-persistence-v1", schedule,
      thresholds: {v_drop: v, s_rise: s, erg_drop: e},
      animals: animals.size, eyes, rows: eyes * schedule.length, all: all.data,
      by_interval: intervals.map((item, i) => ({start: schedule[i], end: schedule[i + 1],
        next: i + 2 < schedule.length ? schedule[i + 2] : null, counts: item.data}))};
  };
  const missingKeys = ("scheduled v_unavailable v_measured v_drop gradable ungradable " +
    "ungradable_detachment erg_assessable erg_drop erg_unknown " +
    "observed_rise observed_joint observed_unknown").split(" ");

  function missingTags(x, y, v, s, percent) {
    if (x.v === null || y.v === null) return ["scheduled", "v_unavailable"];
    const flags = ["scheduled", "v_measured"];
    if (x.v - y.v < v) return flags;
    const graded = x.s !== null && y.s !== null;
    flags.push("v_drop", graded ? "gradable" : "ungradable");
    if ([x, y].some(z => z.view === "ungradable" && z.reason === "detachment")) {
      flags.push("ungradable_detachment");
    }
    const usable = x.quality === "good" && y.quality === "good" && x.erg > 0n;
    const loss = usable && 100n * (x.erg - y.erg) >= percent * x.erg;
    flags.push(usable ? "erg_assessable" : "erg_unknown");
    if (loss) flags.push("erg_drop");
    if (graded && y.s - x.s >= s) {
      flags.push("observed_rise");
      if (loss) flags.push("observed_joint");
      else if (!usable) flags.push("observed_unknown");
    }
    return flags;
  }

  window.sameEyeMissing = function sameEyeMissing(text, scheduleStr, vDrop, sRise, ergDrop) {
    const v = threshold(vDrop, 4), s = threshold(sRise, 4), e = threshold(ergDrop, 100);
    const percent = BigInt(e);
    const schedule = parseSchedule(scheduleStr);
    const {animals, eyes} = parse(text, schedule);
    const all = counts(missingKeys), bounds = {};
    const targets = [["rise", "v_drop"], ["joint", "erg_drop"], ["unknown", "erg_unknown"]];
    for (const [name] of targets) {
      bounds[name] = {min_windows:0, max_windows:0, min_eyes:0, max_eyes:0,
        min_animals:0, max_animals:0};
    }
    for (const [animal, sides] of animals) {
      const required = new Set(), possible = new Set();
      for (const timeline of sides.values()) {
        const seq = schedule.map(t => timeline.get(t));
        const flags = seq.slice(1).map((y, i) => missingTags(seq[i], y, v, s, percent));
        for (const f of flags) all.add(animal, f);
        // Only an ungradable visit ranges over 0..4. Missing imaging has no V.
        const choices = seq.map(x => x.view === "ungradable" ? [0, 1, 2, 3, 4] : [x.s]);
        for (const [name, flag] of targets) {
          const include = flags.map(f => f.includes(flag));
          if (!include.some(Boolean)) continue;
          const [lo, , hi] = optimize(seq, choices, include, s);
          const m = bounds[name];
          m.min_windows += lo;
          m.max_windows += hi;
          if (lo) { m.min_eyes++; required.add(name); }
          if (hi) { m.max_eyes++; possible.add(name); }
        }
      }
      for (const name of required) bounds[name].min_animals++;
      for (const name of possible) bounds[name].max_animals++;
    }
    return {schema:"same-eye-missing-v1", schedule,
      thresholds:{v_drop:v, s_rise:s, erg_drop:e},
      animals:animals.size, eyes, rows:eyes * schedule.length, all:all.data, bounds};
  };
}());
