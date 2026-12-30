# Parallel replay protocol

Written on 30 December 2026 before timing this queue. The [earlier experiment](../PLAN.md) used different code, jobs and worker counts. Do not combine its measurements with these.

* Freeze the public calculation and worksheet checks and their inputs. Use the same single host with one process per command, a pool of 1–4 workers and a fixed Python hash seed. No network jobs, browser work or re-extraction of third-party source files inside this queue. Record errors, invalid attempts and workload changes.
* Run one excluded single-worker pilot. Derive one common ordering by decreasing pilot duration, breaking ties by command name. Keep this ordering for all measured runs.
* Measure 1243, 2314, 3421 and 4132, then reverse the entire sequence. Each digit gives one run's worker count. Use all eight measurements per width. Include dispatch, cold child process starts, executing the checks, collecting output hashes and joining the pool in the wall time. Verify identical completed commands and outputs throughout.
* Report medians, ranges and ratios of medians. Estimate the effective serial fraction from one and two workers only, f = 2 T₂ / T₁ − 1. Use T₁ × (f + (1 − f)/p) to predict p = 3 and 4. Test each absolute relative error against 10% of the observed median. A fitted fraction outside [0, 1] fails the model even if the time prediction is close. Retain the value without clipping.
* Select the smallest worker count within 5% of the fastest median on this host. Report efficiency and worker capacity separately. Compare medians with the idealized load bound and the long tail. A model failure does not invalidate the stopwatch.
* Treat the separate 17-task research graph as a unit-time scheduling problem. Give an attainable schedule and a matching lower bound. No one has run the identical research search serially. Never claim a measured speedup for research or data access from the verification queue.
