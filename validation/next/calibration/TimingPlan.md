# Timing plan for the three-visit search

This measures a full calculation on the [Shayan grid](Linked.md), including checks of all positive fits, separately from the earlier [660-case timing](../parallel/README.md). Reconstruct all 448 rows and verify the 78 constructions in 32 independent jobs, grouped by series, reading, sign, pixel allowance and ordering. Keep the 14 increasing C values within each job so it can reuse a fit at the previous cap. All runs must produce the same grid and match the stored certificate set.

1. Run five unpooled calculations, with no comparisons between workers. For each, measure total elapsed time, serial input and final checks. Place the sum of those serial parts over total time. Use the median fraction s. Save the timings and predictions for one to four workers at 1/(s+(1−s)/p) before the comparisons. This optimistic model ignores dispatch, process launch, system load and uneven work.
2. Run four paired rounds in each condition. Use orders 1243, 2314, 3421 and 4132, reversing the order of conditions on alternating rounds. Compare serial execution without a pool with 2–4 spawned workers. In the fresh condition time launch, all work and shutdown. In the reused condition run one untimed checked pass before timing each configuration. Worker count is bounded by four.
3. Compare ratios of medians, give the paired ranges, retain every timed pass, verify the same result and identify the fastest tested configuration separately. Do not extrapolate to agent time, to the entire evidence review or to another computer. If the speed gain is small, keep the default replay simple.

The [script](timing.py) provides an optional parallel run. The standard replay only needs to verify the measurements and execute the serial workload once.
