# Does a four-worker profile check repay startup?

Protocol written before timing. This is a computation benchmark on a known control table. It covers one reproducible Python batch including the independent arithmetic check. It cannot measure research productivity, browser performance or the cost of a single user query.

## Freeze the work

Use the [rabbit table](../../../repeat/Audit.md) and the [existing profile comparison](../Checks.md). One job contains one pair of amplitude profiles on one grid. Use both eyes of five animals, two adjacent block pairs, both linkage keys and both grids. These 80 jobs reuse animals and readings. For each job check all three input ranges, q = 1, q in [1, 2] and q in [0.5, 2]. In all 240 scenarios compare the fixed-scale minimum against the independent oracle, verify a feasible curve at that minimum, and compare the exact allowed scale intervals at 0%, 5%, 10% and 20% error. Check the within-visit minimum using all pairs of strengths.

Run a single coordinator on the local machine. Time each batch with `perf_counter_ns`, starting before reading and preparing the table. Include resetting solver transition caches, computation, gathering results in job order and hashing the exact results. For one worker use the direct loop. For two and four use a fresh spawn process pool with one job per submitted unit. Include startup, child imports, interprocess transfers and shutdown. Exclude original coordinator launch and imports, environment and source logging and writing the log. Require a common result digest and successful oracle checks in all runs. Stop on a mismatch.

Use six consecutive blocks, the lexicographic permutations 124, 142, 214, 241, 412, 421. Include all 18 measurements. No pilot, warm-up, repeats chosen by speed, outlier removal, fitted batch size or selection of subcases.

## Decision fixed in advance

Let T1, T2 and T4 be the respective median elapsed times. Estimate the effective serial fraction `f = 2 T2 / T1 − 1` using only the first two worker counts. Forecast `P4 = T1 × (f + (1 − f)/4)` without clipping f. The test passes if f lies in [0, 1] and `abs(P4 − T4) / T4 ≤ 0.10`. Four workers are held out from this fit. Report actual speedup T1/T4, the elapsed difference T4 − T1/4 from perfect division, and the fastest observed median. Report T4 − T2 to show the incremental return from doubling the worker count. A prediction miss does not invalidate the arithmetic. Startup and resource contention can change with worker count. No hardware or cost extrapolation.
