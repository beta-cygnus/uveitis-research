# Will changing the verification queue shorten a full local replay?

The [frozen queue](https://github.com/beta-cygnus/uveitis-research/tree/204b2798c9413e837ea9f623b164f9003460fd8d) contains 477 files and 137 commands with 214 unit tests. The [runner](schedule.py) records the snapshot and command fingerprints before timing. This extends the [earlier Python comparison](../Work.md) to the installed offline Node and browser checks. Those earlier timings inform the design only. No treatment of software speed as scientific or investigator productivity is warranted.

## Fixed work and order

Use one trusted, clean snapshot with the original tail order in `verify.commands(False, True)`. At invocation save the tree digest (same file algorithm as [bench.py](../bench.py)), full public command inventory, its digest and count, both permutations, design, plan and runner digests, runtime versions, and whether Chromium is explicitly selected. Abort on changed snapshot or runtime, different per-command test counts, or any check failure. Keep the incomplete log if interrupted. Restart a failed experiment from the beginning with a new output and disclose the failure. No stopping for promising or disappointing performance, no removed outliers.

* A is the original queue. For B retain submission order within the three classes defined by the verifier's Python-only, Node-enabled and browser-enabled inventories. With P Python-only commands and C browser checks, queue browser j after floor(jP/(2 max(1,C−1))) Python jobs, with zero-based j. Queue Node-dependent job j after floor((2j+1)P/(4N)) Python jobs, with N such checks. At the same insertion position put browser jobs before Node jobs. For P=128 the three browsers go after 0, 32 and 64 Python tasks. B also uses a shared lock for browser jobs to prevent simultaneous launches. A permits browser overlap. The comparison tests the combined change and cannot isolate each contribution.
* Warm up once on B with two workers. Then measure B in four blocks, 1243, 2314, 3421, 4132. Each worker count appears once per position with every other predecessor once within blocks. Then compare A and B only at four workers in four consecutive pairs AB, BA, BA, AB. All 25 runs must pass. Keep the paired phase separate from the worker-count phase.
* Use the snapshot's environment, child processes and output checks. One coordinator submits to a thread pool. Slots include waits and may involve multiple operating system processes, especially Chromium. Use a shared workstation under comparable load. Preserve all observed slow runs. No network data, screenshots or coordinator logs in the snapshot.

## Fixed measures

Primary order endpoint is the median of four within-pair wall reductions (A − B)/A. Adopt the changed submission order at four workers only if this is ≥5%, B is strictly faster in at least three pairs, and both AB and BA median reductions are positive. Otherwise retain A. Report all four pairs. This is a local engineering threshold with little precision. It is possible to improve occupancy while losing time.

For B alone report worker-count medians, within-block speedups, median speedup T1/Tn, efficiency, occupied slot fractions and ranges. Prefer the fastest measured median for B on this host, retaining fewer workers for exact ties. Fit f = 2T2/T1 − 1 from the first two worker-count medians and predict T3 and T4 using T1 × [f + (1 − f)/n]. Report signed (prediction − observed)/observed and ±10% checks. Leave out-of-range f untruncated and call such fits nonphysical. These comparisons describe this queue only. Browser contention, caching and unrelated work can change both results.

Time from just before pool creation to after shutdown, including each launch, check and join. Job intervals span launch through checked completion in nanoseconds relative to the start, stored in original inventory order. A worker waiting on the browser lock adds to wall time but that wait is excluded from job durations. Occupied fraction sums job durations over slots × wall time. It measures concurrent checks, not CPU usage. Exclude inventory, file hashing, preflight version probes, log writes and warm-up from trial medians. A run digest protects against accidental changes and does not authenticate a machine or a result.

## Use

Python 3.11+ standard library for the coordinator. Install nothing during the test. Supply the existing Node on PATH, Playwright resolvable from the snapshot's browser scripts and their usual local Chromium (optionally CHROME_PATH). The trusted snapshot must have no .git, links, caches or active edits. Place dependencies, script copies outside the snapshot when needed, and the new output strictly outside. Only run trusted project code. Dry mode imports its verifier without launching any checks and may inspect an active checkout, ignoring top-level .git. It does not test browser availability.

```text
python -B -S parallel/schedule/test_schedule.py
python -B -S parallel/schedule/schedule.py dry SNAPSHOT
python -B -S parallel/schedule/schedule.py run SNAPSHOT new.json
python -B -S parallel/schedule/schedule.py check new.json --root SNAPSHOT
python -B -S parallel/schedule/schedule.py check new.json
```

To pin an independently obtained tree digest, append `--expect HEX_DIGEST` to run. The optional root check compares the actual files and inventory. Without it the checker validates the self-contained log and recomputes the summary. Keep the paired runner and plan with the result. Only relative task tokens, digests, counts, versions, timings and study metadata appear in the log. No output from child processes is saved.
