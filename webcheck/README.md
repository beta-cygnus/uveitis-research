# Same-eye browser calculator

[The browser library](same-eye.js) mirrors the [offline Python auditor](../archive/README.md). It evaluates a single linked animal archive in memory. Both report aggregate counts only. Use the same fixed cohort, schedule, grading and ERG requirements in either tool. A flag indicates a recorded co-occurrence. It cannot distinguish new damage from a change in visibility.

## Interface

The library runs as a classic script in a modern browser supporting BigInt. It has no dependencies, file access, network activity, DOM updates, logging or storage. All five inputs are required. For the **fictional** [example CSV](../archive/synthetic.csv), call

```js
const report = window.sameEyeAudit(text, "0,7,14", 1, 1, 20);
```

Supply the unmodified CSV string and the original schedule as a comma-separated string. Thresholds for the V decrease, S increase and ERG percentage decrease accept integers or their canonical unsigned decimal strings. The ranges are 1–4, 1–4 and 1–100. The example values have no clinical interpretation.

The function returns the aggregate `same-eye-v1` object or throws an `Error` with a validation message. Show only `error.message` and clear any older report on a failed import. The example yields `report.all.joint` equal to `[2,1]`, meaning two intervals in one animal. Protect small counts when sharing results.

**For interface authors.** Enforce the 5,000,000-byte limit before reading a local file. Preserve original bytes, including a possible byte-order mark, for rejection. A default text reader can remove that mark before validation. Read bytes, reject any above 127 and decode directly, or use a UTF-8 decoder with `{fatal:true, ignoreBOM:true}` so an initial mark remains in the string. Do not trim or normalize the CSV or schedule. The library validates original LF and CRLF endings and rejects non-ASCII, NUL and malformed rows. It compares decimal ERG thresholds using integer millionths.

## Cross-check

From this folder, with Python 3.10+ and Node.js 18+ on PATH, run

```sh
python -B parity.py
```

Overrides are `--archive DIR` for the directory containing archive.py and synthetic.csv, `--node PATH` for the Node executable and `--library PATH` for the calculator. Optionally use `--page FILE` to confirm the same library source appears inline after normalizing line endings. This source check does not exercise page controls or file decoding.

The Python harness and [Node helper](runner.cjs) exchange only invented test cases and responses in memory. They compare all fields of 76 valid results and rejection of 147 invalid inputs, including 50,000 rows, 128 visits, near-threshold decimal values, missing and poor recordings, zero baselines, grade 5, duplicate records, byte limits and invalid schedules. No package install, downloads or result files are needed.
