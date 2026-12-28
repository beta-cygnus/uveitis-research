# Verification batch timing plan

Recorded before the six full runs on 28 December 2026. This test concerns waiting for a repeat of a local verification suite. The individual numerical solver, the dependency graph and research time are separate questions.

* Use the same working tree and the 48 commands in [replay.py](../replay.py) with `--node`. Its LF-normalized source SHA-256 is `8d3e4ca8e83fe141019e49192f5e5c90e2b3b192052c46bab2e8aace690d12d5`. Check the list, the source files of the commands and the browser page for changes. No browser session or acquisition of original data.
* Measure three sequential rounds with job limits **1 then 4, 4 then 1, 1 then 4**. No warm-up, discarded timings or concurrent trials. Each trial starts a fresh Python process with `-B -S` and includes interpreter and child startup, verification, output collection and shutdown in monotonic elapsed time. Require successful exit, empty standard error and exactly the 48/48 success summary each time. Stop on a failure or if the batch would exceed three minutes.
* Report all six wall times, the ratio and difference of the two medians and the three paired speedups. Show the ideal T₁/4 with zero overhead and perfect divisibility only as a comparison. The separate 660-case serial fraction does not apply.
* If time permits within the same cap, run each listed command directly once after the trial, in order with the same environment, to identify large checks. This extra profile does not enter the medians and cannot isolate process startup from execution cost.

One shared Windows machine. Files may be cached from earlier work. Background load, antivirus scans, process placement, thermal state and filesystem caching are uncontrolled. Three rounds do not balance order exactly.
