# Which archived measurement would change a lab decision?

28 December 2026 UTC · Exploratory extension to the [recording analysis](../calibration/README.md) and [original validation criteria](../../PLAN.md). The previous chart readings, the paper’s reported means, previous simulations and early leads on waveform sources were already known. The questions below precede the new group calculations. Source checks started in parallel. This is a working plan, not a clinical protocol or preregistration.

## What would be useful?

* **Shayan first.** [The paper](https://pubmed.ncbi.nlm.nih.gov/42988249/) reports a difference in dark-adapted b-wave change at weeks 8 and 12. Does a difference survive removal of the shared trough? A common visit-wide recording change and different gains across groups have different implications. Check week 10 as well and keep the original endpoint distinct from a derived one. Do not reconstruct a significance test from unlabeled dots.
* **Bristol.** Focus on a change to an existing interpretation or choice of records. Compare the added value with [what the group already reviews](../Impact.md). An ERG project only proceeds locally if appropriately linked absolute recordings exist. A second OCT view only adds value if it could alter an earlier call. Do not infer an unmet need from a paper alone.
* **External evidence.** Look for independent longitudinal inflammation and injury, independently assessed visibility at comparable fields, and quality-accepted absolute ERG in the same eye. Evaluate the three questions separately and together. Recheck supplements, study overlap and sample accounting. Do not combine unrelated archives.

## Checks and stopping rules

1. Recheck the public Shayan record, definitions, sign, time, denominator and representative examples. Keep examples separate from anonymous chart summaries unless the original links exist.
2. Search for independent gain references with known input or simultaneous comparable signals. Distinguish electronic gain, optical input, electrode effects and ordinary variation in repeat recordings. Compare supplied marks and alternative readings of the same stored signal where possible. An assumed time window, other species or unknown recording state cannot calibrate this mouse experiment.
3. Use both coordinate readings and ±2 and ±4 source pixels per dot and axis tick. Use the same axis for the two groups within each panel. Compare the plotted and printed means, retaining discrepancies. Keep a-wave magnitude primary and reversed sign as a check. Evaluate the difference of average changes only if the same eyes, waveforms and weights contribute to both waves within each group. Report worst cases under explicit gain and amplitude assumptions. Test loss of those assumptions.
4. Explore sensitivity on an independent set of recorded eyes. State which quantities come from data and which are simulations. Without a transferable upper bound, solve for what the original laboratory would need to check. Do not present a plausible setting as an estimated artifact.
5. Report what a laboratory could decide locally, document a stopping condition and test the code on boundary cases and counterexamples. Retain local review only. No contact, new animal work or externally hosted data collection.

## Execution

After scope, review the source, gain, time marks and external evidence concurrently. Validate the arithmetic independently. Compare a four-worker schedule with the dependency lower bound. Time identical local work at one to four workers, with results checked against the serial output. Separate the Amdahl prediction from observed wall time and research overlap. Reuse a small local machine. No external compute is justified for this scale.
