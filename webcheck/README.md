# Same-eye browser calculator

[The browser library](same-eye.js) mirrors four offline Python analyses of a single linked animal archive. All return aggregate counts only. Use the same fixed cohort, schedule, grading and ERG requirements throughout. Verify the same eye and comparable field in the archived images. The CSV alone cannot distinguish new damage from a change in visibility.

## Interface

The library runs as a classic script in a modern browser supporting BigInt. It has no dependencies, file access, network activity, DOM updates, logging or storage. Supply every argument shown. For a **fictional** three-visit [example CSV](../archive/synthetic.csv), call

```js
const report = window.sameEyeAudit(text, "0,7,14", 1, 1, 20);
const bounds = window.sameEyeUncertainty(text, "0,7,14", 1, 1, 20, 1, 0);
const followup = window.sameEyePersistence(text, "0,7,14", 1, 1, 20);
const missing = window.sameEyeMissing(text, "0,7,14", 1, 1, 20);
```

Supply the unmodified CSV string and the original schedule as a comma-separated string. Thresholds accept integers or canonical unsigned decimal strings. The ranges for the V decrease, S increase and ERG percentage decrease are 1–4, 1–4 and 1–100. The example values have no clinical interpretation.

* [Audit](../archive/README.md) returns `same-eye-v1`. The example yields `report.all.joint` equal to `[2,1]`, meaning two intervals in one animal.
  The additive `report.by_window_view[0].by_visibility.clear` gives the first scheduled window with clear views. Compare `both` among `v_drop` with `s_rise_no_v_drop` among `no_v_drop` in the **same** window. Use the first element of each pair for eye-window fractions and the second to see animal support. A zero denominator means unavailable. Neither the comparison groups nor the visibility groups guarantee distinct animals.
* [Uncertainty](../intervals/README.md) returns `same-eye-uncertainty-v1`. The final two arguments, `hidden` and `reader`, each accept 0–4. They allow extra categories on partial views and symmetric uncertainty on all gradable views. Each visit keeps one structural grade across adjacent intervals. An original rise may shift into a neighboring interval. Compare `counts.retained_rise` with `counts.any_rise` to distinguish survival in place from the total still required.
* [Persistence](../persistence/README.md) returns `same-eye-persistence-v1`. After a clear pair with both changes, check the immediate next scheduled visit. Compare its structural grade with the first grade if clear. An unclear or missing follow-up contributes only to the upper bound for retention. A pair with no scheduled follow-up is reported separately. `retained_joint` uses ERG on the original pair and cannot establish a persistent ERG drop.
* [Lost structural views](../missing/README.md) returns `same-eye-missing-v1`. Here `all.v_drop` includes qualifying measured V falls even if S is ungradable. Hold every observed S fixed. The bounds assume an ungradable S could take a category 0–4. If no such scale applies, report exclusions alone. Unavailable V and unusable ERG stay unknown.

On failure each function throws an `Error` with a validation message. Show only `error.message` and clear any older reports. Protect small counts when sharing results.

**For interface authors.** Enforce the 5,000,000-byte limit before reading a local file. Preserve original bytes, including a possible byte-order mark, for rejection. A default text reader can remove that mark before validation. Read bytes, reject any above 127 and decode directly, or use a UTF-8 decoder with `{fatal:true, ignoreBOM:true}` so an initial mark remains in the string. Do not trim or normalize the CSV or schedule. The library validates original LF and CRLF endings and rejects non-ASCII, NUL and malformed rows. It compares decimal ERG thresholds using integer millionths.

## Cross-check

From this folder, with Python 3.10+ and Node.js 18+ on PATH, run

```sh
python -B parity.py
python -B extended.py
```

Both support `--node PATH` for the Node executable and `--library PATH` for the calculator. The audit test accepts `--archive DIR` for the directory containing archive.py and synthetic.csv. Optionally use `--page FILE` with that test to confirm the same library source appears inline after normalizing line endings. This source check does not exercise page controls or file decoding. The extended test accepts `--root DIR` for a trusted project containing archive, intervals, persistence and missing. Use `--audit-parity FILE` to locate parity.py and `--missing DIR` to locate a separate missing.py and synthetic.csv.

The Python audit test and its [Node helper](runner.cjs) compare all fields of 76 valid results and rejection of 147 invalid inputs. The helper requires exactly the four enumerable public functions above. Cases cover 50,000 rows, 128 visits, near-threshold decimals, missing and poor recordings, zero baselines, grade 5, duplicates, byte limits and invalid schedules.

The [extended test](extended.py) and [second helper](extended.cjs) reuse those fixtures, including 60 randomized archives. They add all three companion examples, 1,000 three-visit clear/partial grade paths, 216 paths through structural grades and ungradable visits, uncertain follow-up and invalid allowances. They compare 140 complete uncertainty reports and 187 rejections. Persistence and lost views each have 180 complete reports and 147 rejections. These checks test agreement with the Python calculations. They do not validate the underlying assumptions. Both tests use only invented inputs and in-memory responses, with no package install, downloads or result files.

Optional `node boundary.cjs` runs all four functions on a 50,000-row fictional archive generated in memory. It checks the window-by-visibility counts at two V cutoffs, opposite comparator membership in a fellow-eye pair, wider uncertainty, output privacy and rejection at 50,001 rows. It does not test browser responsiveness.
