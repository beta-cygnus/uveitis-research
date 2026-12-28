# Does parallel execution save time for this mouse analysis?

28 December 2026 UTC. Protocol for a fresh local measurement after the display and results were built. Earlier rabbit timings, informal build latency and the size of the tables are known. No forecast is assumed to hold. This is the offline generation of the full 800-row mouse table. The delivered page already contains those counts and does not run this job.

One batch reads and checks the normalized input, selects the 60 current control pairs, calculates both strength splits at four tolerances using [the exact limits](Frontier.md), checks the complete result and takes a digest. Use fixed submission order, exact fractions and the same verification for each run. Time elapsed from input reading through verification and digest, including process startup, transfer and shutdown for multi-worker runs. Exclude starting the coordinator, printing and writing the timing log.

Run the one-worker case directly and the two- and four-worker cases with new Python process pools and eight tasks per batch. After a two-worker warm-up, run all six lexicographically ordered permutations of 1, 2 and 4. Require the same output digest for all 18 timed runs. Report medians, ranges, speed ratios, paired block winners and the recommendation for an occasional regeneration. Keep failed predictions and any reason for invalidating a run. Avoid unrelated intensive work during measurement.

Use only the one- and two-worker medians to fit the Amdahl serial fraction f = 2 T₂/T₁ − 1. Predict T₄ = T₁(f + (1−f)/4) without truncating f. Compare with T₄ observed using absolute error divided by the observed median, with 10% tolerance. A fraction outside [0, 1] is inconsistent with the model even if that forecast happens to be close.

The [23-task schedule](../../../TASKS.md) counts idealized stages. Neither this Python test nor the scheduling proof estimates the speed of research or the value of clinical evidence.
