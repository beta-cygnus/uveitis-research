# Can an outside archive adjudicate the same-eye finding?

Opened 28 December 2026 UTC, before integrating this search. [Live work and dependencies](../TASKS.md) · [Prior evidence](../ledger/SEARCH.md) · [Lab decision](../NEXT.md)

The [original example](../source/README.md) concerns a fall in vitreous grade and a rise in a structural grade. A clearer view can reveal an existing abnormality. Electrical recovery or decline is a different outcome. Our target is an independent preclinical noninfectious uveitis series that can separate those explanations. A useful negative result can rule out a proxy or show why a claim would be too strong.

## What would change the evidence status?

| Question | Minimum to attempt a test | What we will evaluate |
|---|---|---|
| Q1 · Same eye | An independent animal experiment with source-confirmed animal, side and visit keys across an interval. Separate inflammation and retinal injury observations at both visits. | Recompute the joint change. Compare with eligible non-falls in the same window, retain missing visits and count distinct animals. A single identified example can demonstrate possibility. A cohort estimate needs the whole eligible denominator. |
| Q2 · Visibility | A field or region that can be compared across the Q1 visits, documented gradability or visibility independent of the disease score, and independent masked assessments. | Separate retained, newly visible and lost fields. Test whether a structural change persists in comparable views and on rereading. A view lost to opacity is a missing observation. |
| Q3 · Function | Repeated absolute ERG amplitudes for the same eye with compatible wave, adaptation, stimulus, units, acquisition and trace quality. | Compare like with like over the same interval. Report timing separately. Reject ratios without absolute values, anonymous dots, unqualified recordings and substitutions of the fellow eye. |

Track each component and whether the **same series** satisfies all three. A directly testable component still needs its calculation and limitations reported. Human studies, related diseases, single visits, optical controls and aggregate bounds can challenge particular assumptions. They remain separate from direct replication. Do not combine eyes across studies, equate thickness with injury, count vitreous haze twice as clarity or treat a measured association as an intervention effect.

## Search and cost controls

Four parallel assignments cover rodent uveitis, other animals, human ocular inflammation and the Bristol archive plus optical controls. Check original figures, file manifests, supplements and legitimate public records. Keep evidence at the level the source supports. Distinguish an absent measurement from unavailable files. Check study overlap, terms and key uniqueness. Prioritize small tables over image volumes. Do not publish identifiable records, restricted files or correspondence. Searches are targeted and cannot establish worldwide absence.

Decide whether the proposed check could change a concrete lab interpretation or its choice of images to read. Stop adding predictors if no valid linked outcome or decision exists. Reopen a blocked candidate when an accessible file, independent grading or a reliable key appears.

## Timing protocol set before the new benchmark

Time the actual Python verification queue from the immutable [v2026.12.28 release](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28), commit `c0af2aa23c713d2a28ee025734f82838fe7ac74f`. Keep the 69 commands, inputs, checks, interpreter and order fixed. Use the release verifier and its per-process numerical thread caps. Include dispatch, each child process, result checks and joins. Exclude network, file fingerprinting, browser checks and researcher time. Record per-command timing to expose the long tail.

* One warm-up at two workers, then six blocks containing all permutations of 1, 2 and 4 workers. Retain all valid runs, report failures and verify the same command outcomes. Report median wall time, range, paired ratios and efficiency.
* Estimate the Amdahl fraction using one and two workers only, `f = 2 T2 / T1 − 1`. Forecast `T4 = T1 [f + (1 − f)/4]`. Check absolute relative error against a predeclared 10% tolerance using observed four-worker time as denominator. Report invalid fractions without clipping. Also report the effective residual at four workers. A passing forecast describes one queue on one host.
* Use median serial job times to estimate the load bound `max(sum / 4, longest)` and simulate the actual queue versus longest-first. If scheduling alone suggests a material improvement (at least 5% shorter), test both orders at four workers with three pairs in each order. Preserve identical results.
* Report the research assignments and elapsed overlap separately. Without a serial rerun of the same searches there is no measured speedup for discovery. Parallelism cannot supply missing external observations.
