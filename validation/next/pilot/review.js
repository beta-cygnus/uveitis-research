// Local two-visit, two-orientation audit. No file, network, storage or UI access.
function review(csvString, earlierNumber, laterNumber) {
  "use strict";
  const header = "study,animal,eye,day,line,image,region,masked,hyaloid,view_a,call_a,view_b,call_b,prior";
  const priorCodes = ["missed", "noted", "limited", "pending", "unknown"];
  const unresolved = ["missing", "unread", "inadequate", "unverified_region", "unmasked",
                      "uncertain", "disagreement"];
  const comparable = ["visible_to_absent", "absent_to_visible", "visible_both", "absent_both"];
  const slots = ["H0", "H1", "V0", "V1"];

  function requireValid(ok, message) {
    if (!ok) throw new Error(message);
  }
  function code(s) {
    if (!s.length || s.length > 40) return false;
    for (let i = 0; i < s.length; i++) {
      const c = s.charCodeAt(i);
      if (!(c >= 48 && c <= 57 || c >= 65 && c <= 90 || c >= 97 && c <= 122 ||
            i > 0 && (c === 45 || c === 95))) return false;
    }
    return true;
  }

  // Numeric arguments represent canonical study days, never inferred from the file.
  const days = [earlierNumber, laterNumber];
  requireValid(days.every(d => Number.isInteger(d) && d >= 0 && d <= 999999 && !Object.is(d, -0))
               && earlierNumber < laterNumber, "Choose two increasing study days.");
  const clock = days.map(String);
  const formatError = "File too large or not ASCII.";
  requireValid(typeof csvString === "string" && csvString.length <= 6000000, formatError);
  for (let i = 0; i < csvString.length; i++) {
    if (csvString.charCodeAt(i) > 127) throw new Error(formatError);
  }
  // Avoid RegExp static capture of the last matched input. Allow one final LF or CRLF.
  let csv = csvString.replaceAll("\r\n", "\n");
  if (csv.endsWith("\n")) csv = csv.slice(0, -1);
  const lines = csv.split("\n", 40002);
  requireValid(lines[0] === header, "Incorrect header.");
  requireValid(lines.length > 1 && lines.length <= 40001, "Need 1 to 10000 eyes and four rows per eye.");
  const images = new Set();
  const roster = new Map();
  let study;
  for (let i = 1; i < lines.length; i++) {
    const msg = "Row " + (i + 1) + " ";
    const row = lines[i].split(",", 15);
    requireValid(row.length === 14, msg + "has the wrong field count.");
    const [source, animal, eye, day, axis, image, region, mask, hyaloid, a, x, b, y, prior] = row;
    requireValid(code(source) && code(animal) && ["L", "R"].includes(eye),
                 msg + "has an invalid study or eye key.");
    if (i === 1) study = source;
    requireValid(study === source, msg + "mixes studies.");
    requireValid(clock.includes(day) && ["H", "V"].includes(axis), msg + "is outside the schedule.");
    const slot = axis + clock.indexOf(day);
    const key = animal + "|" + eye;
    if (!roster.has(key)) roster.set(key, {animal, views: Object.create(null)});
    const {views} = roster.get(key);
    requireValid(!views[slot], msg + "duplicates a scheduled view.");
    requireValid(slot === "V1" ? priorCodes.includes(prior) : !prior, msg + "has an invalid prior status.");
    let verdict;
    if (!image) {
      requireValid(!row.slice(6, 13).some(Boolean), msg + "assigns readings to a missing view.");
      verdict = "missing";
    } else {
      requireValid(code(image) && !images.has(image), msg + "needs a unique image key.");
      images.add(image);
      requireValid(!region || code(region), msg + "has an invalid field code.");
      requireValid([mask, hyaloid].every(v => ["yes", "no", "unknown"].includes(v)),
                   msg + "needs a mask and hyaloid status.");
      for (const [view, call] of [[a, x], [b, y]]) {
        const valid = view === "clear" ? ["visible", "absent", "uncertain"].includes(call)
                                        : ["inadequate", "unread"].includes(view) && !call;
        requireValid(valid, msg + "has inconsistent readability and call.");
      }
      if (a === "unread" || b === "unread") verdict = "unread";
      else if (a === "inadequate" || b === "inadequate") verdict = "inadequate";
      else if (!region) verdict = "unverified_region";
      else if (mask !== "yes") verdict = "unmasked";
      else if (x === "uncertain" || y === "uncertain") verdict = "uncertain";
      else if (x !== y) verdict = "disagreement";
      else verdict = x;
    }
    views[slot] = {verdict, region, hyaloid, prior};
  }
  for (const {views} of roster.values()) {
    requireValid(slots.every(slot => views[slot]), "Incomplete schedule. Include absent views.");
  }

  function transition(first, last) {
    const x = first.verdict, y = last.verdict;
    for (const reason of unresolved) if (x === reason || y === reason) return reason;
    if (first.region !== last.region) return "different_region";
    return x === y ? x + "_both" : x + "_to_" + y;
  }
  function group(names) {
    return Object.fromEntries(names.map(name => [name, {eyes: 0, mice: new Set()}]));
  }
  const result = {
    coverage: group(["roster", "comparable_H", "comparable_V", "both_comparable"]),
    missing_images: group(slots),
    horizontal: group([...unresolved, "different_region", ...comparable]),
    late_V_after_H_loss: group([...unresolved, "visible", "absent"]),
    exceptions: group(["all", "comparable_V_pair", "hyaloid_flagged", "hyaloid_unknown", "no_hyaloid_flag"]),
    prior_among_exceptions: group(priorCodes)
  };
  for (const {animal, views} of roster.values()) {
    const add = counter => { counter.eyes++; counter.mice.add(animal); };
    for (const slot of slots) {
      if (views[slot].verdict === "missing") add(result.missing_images[slot]);
    }
    const {H0, H1, V0, V1} = views;
    const h = transition(H0, H1), v = transition(V0, V1);
    add(result.coverage.roster);
    if (comparable.includes(h)) add(result.coverage.comparable_H);
    if (comparable.includes(v)) add(result.coverage.comparable_V);
    if (comparable.includes(h) && comparable.includes(v)) add(result.coverage.both_comparable);
    add(result.horizontal[h]);
    if (h === "visible_to_absent") add(result.late_V_after_H_loss[V1.verdict]);
    if (h !== "visible_to_absent" || V1.verdict !== "visible") {
      requireValid(V1.prior !== "missed", "A confirmed miss needs a qualifying two-view exception.");
      continue;
    }
    add(result.exceptions.all);
    if (comparable.includes(v)) add(result.exceptions.comparable_V_pair);
    const flags = [H0.hyaloid, H1.hyaloid, V1.hyaloid];
    const label = flags.includes("yes") ? "hyaloid_flagged"
                  : flags.includes("unknown") ? "hyaloid_unknown" : "no_hyaloid_flag";
    add(result.exceptions[label]);
    add(result.prior_among_exceptions[V1.prior]);
  }
  for (const group of Object.values(result)) {
    for (const counter of Object.values(group)) counter.mice = counter.mice.size;
  }
  return result;
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = review;
  module.exports.review = review;
}
