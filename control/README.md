# Does an opacity flag identify the eye with the smaller response?

**In this mouse screen, a lens opacity flag alone was a poor guide.** The flagged eye had the lower light-adapted b-wave in 61/127 mice and the lower dark-adapted b-wave in 66/127. The direction changed between conditions in 41/127. In comparison animals, the choice of side mattered even when neither eye had an opacity flag.

These are public [IMPC](https://www.mousephenotype.org/) recordings from the Jackson Laboratory (JAX). They test one measurement assumption in a separate setting. They do not measure inflammatory clearing, explain why an ERG differs, or validate the Bristol hypothesis.

## Why the result matters

For 68 matched cases with a right lens flag, the right eye had a lower dark-adapted b-wave in **47 cases and 47 comparison mice**. For 57 matched cases with the left flag, the left eye had the lower response in **17 cases and 18 comparison mice**. The asymmetry persists overall in the [reserved records](Holdout.md), which are dominated by earlier recording dates. Recent years differ. Treating an opacity flag as a correction for functional loss would obscure this alternative explanation. Side and recording order deserve separate fields.

The [plan](https://github.com/beta-cygnus/uveitis-research/blob/70c46a9fc4df2efa9ea02c5ac717a97fc1a62c0c/control/PLAN.md) preceded retrieval of the amplitudes. The primary set uses eye procedure IMPC_EYE_001 and recording procedure JAX_ERG_003. Each pair comes from the same animal and ERG session. Among the 190 primary cases, 188 exams were 1–5 days before recording. Only one lens case and one corneal case shared the recording date. No same-session timing was verified. All 190 come from 2019–23. An earlier flag cannot establish opacity at recording. Separate corneal and lens categories, normal vitreous and normal retinal structure codes were required. That is a screen, without proof of clear fields, normal tissue or known severity.

| One flagged side | ERG b-wave | Flagged side lower | Median flagged / fellow | Ratio ≤0.8 | Lower, sides equally weighted |
|---|---|---:|---:|---:|---:|
| Lens | Light | 61/127 | 1.021 | 29/127 | 47.9% |
| Lens | Dark | 66/127 | 0.983 | 29/127 | 50.3% |
| Cornea | Light | 31/63 | 1.006 | 14/63 | 53.8% |
| Cornea | Dark | 29/63 | 1.071 | 15/63 | 46.1% |

Only 16/127 lens and 9/63 cornea pairs met the 0.8 example in both conditions. The [side counts](samples.csv) and [cross-condition table](conditions.csv) retain the difference between two separate totals and their actual intersection. The 20% threshold is illustrative. A difference between eyes at one visit cannot identify a change from baseline.

## Which records survived?

* In a 5,321-mouse frame with a left photopic b-wave entry, 281 unilateral flags identified 269 mice. In order, we excluded one whose exam followed ERG, 18 with unavailable vitreous status and 15 with ambiguous, additional or unavailable opacity status. None of the 20 positive vitreous abnormalities in the source query linked to this frame. This does not establish absence of inflammation.
* The 235 remaining cases include 190 under the primary eye procedure with both ERG conditions available. In the newer IMPC_EYE_003 procedure the retinal structure field is absent. Among 33 lens and 12 corneal cases there, the flagged eye had the lower photopic response in 12 and three respectively. Only 16 and seven had scotopic pairs. We report these separately.
* For each case we nominated up to two other mice on the same date and of the same sex without a unilateral flag. We prioritized identical allele and zygosity, sample group and proximity in age, then sorted on the public specimen ID. We required a compatible eye exam with both opacity flags explicitly absent before accepting a comparison. See [design](PLAN.md) and [source checks](Sources.md).

## How sensitive is the comparison to matching?

The first eligible candidate gives 125 lens matches using 113 distinct animals and 61 cornea matches using 59 distinct animals. We kept the case side as the index in its comparison. The [paired results](comparisons.csv) show contributions from each side, candidate reuse, same allele with zygosity or both wildtype, and the range after removing individual recording dates.

| Cases | Condition | Lower on index side, case | Comparison, first eligible | Comparison, last eligible |
|---|---|---:|---:|---:|
| Lens | Light | 60/125 | 76/125 | 60/125 |
| Lens | Dark | 64/125 | 65/125 | 64/125 |
| Cornea | Light | 29/61 | 36/61 | 36/61 |
| Cornea | Dark | 27/61 | 33/61 | 36/61 |

Changing comparison priority after the fact eliminates the apparent 12.8 percentage point light-adapted lens contrast. Removing one date at a time leaves the original contrast between −13.93 and −11.38 points. Choosing the last eligible control is a stress test. It illustrates a dependency that date sensitivity alone misses. [Independent SQL replay](sql/README.md) checked the same observations.

No estimate here separates media transmission from retinal differences, exam timing, technical variation, unequal severity, selective recordings or shared litters. A small, inconsistent association does not establish no effect. Do not adjust amplitudes using these fractions. Preserve measured visibility and recording comparability separately.
