# Does the ERG comparison depend on pairing the eyes?

**Both recorded-eye comparisons keep the same direction under every grouping into one or two eyes per animal.** The conclusion can reverse if only animals with complete pairs are retained or if missing fellow eyes are included.

[Chu’s UCL thesis, §3.7, pp. 91–93, Fig. 17F](https://discovery.ucl.ac.uk/id/eprint/1461402/1/Colin_Chu_Thesis_Final_Feb_2015_reduced_siz.pdf._REDACTED.pdf#page=92) reports 67% of CFA eyes and 17% of EAU eyes at or above a common wild-type reference mean for scotopic b-wave amplitude. Chu reports no statistically significant difference in group amplitudes. We found no separate test of the 67% and 17% threshold fractions. The [caption and results](https://discovery.ucl.ac.uk/id/eprint/1461402/1/Colin_Chu_Thesis_Final_Feb_2015_reduced_siz.pdf._REDACTED.pdf#page=93) set the day-60 reference at 311 µV using three additional wild-type mice. This threshold is specific to that comparison. The OCT cohort also underwent ERG, with a similar decline in concurrent controls. Baseline normalization did not resolve it. We could not verify the day-60 eye counts, laterality, exclusions or link to individual OCT records. The day-40 pilot counts and the [31 eyes in the publication’s scoring comparison](https://doi.org/10.1371/journal.pone.0063002.g005) belong to different analyses.

Treat the displayed percentages as unweighted fractions rounded to the nearest whole percent. Include both half-point boundaries conservatively. Assume one observation per recorded eye, one or two such eyes per represented animal, and a fixed common threshold.

| Fraction of represented animals | CFA envelope | EAU envelope |
|---|---:|---:|
| At least one recorded eye meets the threshold | 49.81–100% | 8.99–35% |
| All recorded eyes meet it | 33–80.60% | 0–29.79% |

For one recorded eye, both tests use that single result. These are deterministic bounds, displayed to two decimals. They provide no population inference, baseline change, trace acceptance or evidence about animals absent altogether. [Chu et al., Fig. S3](https://doi.org/10.1371/journal.pone.0063002.s003) links repeated OCT images within a column. It supplies no eye key tying those columns to these electrical observations.

## Why the bounds hold

Let k eyes meet the threshold and m fall below, with n = k + m > 0 and p = k/n. Write ceil for rounding up to an integer.

* **Minimum with at least one.** Pair passes together as far as possible and leave failures single. The fraction is ceil(k/2) / (ceil(k/2) + m). This uses the fewest possible animals with a pass and the most without one.
* **Maximum with at least one.** Separate the passes, attach up to one failure to each and pair remaining failures as far as possible. The fraction is k / max(k, ceil(n/2)). No more than k animals can pass and at least ceil(n/2) must be represented.
* **All recorded eyes.** Subtract the opposite limits for at least one failure from one, exchanging k and m.

These constructions are sharp at fixed counts. Dropping integer rounding gives enclosing intervals p/(2−p) to min(1,2p) and max(0,2p−1) to 2p/(1+p). Substitute p in [0.665,0.675] or [0.165,0.175]. Even the closer comparison separates because 0.33 exceeds 14/47.

## What to check in an archive

Count singletons first. Let u bound the proportion of **recorded eyes** from animals contributing only one eye, separately in each group. If 2 of 12 eye records are singletons, u = 2/12 even though those records come from two of seven animals.

| Target | Possible eye fraction q after changing the denominator | Sufficient u for at least one | Sufficient u for both |
|---|---|---:|---:|
| Keep complete pairs only | (p−u)/(1−u) to p/(1−u) | <31.5% | <15.5% |
| Include missing fellows of represented animals | p/(1+u) to (p+u)/(1+u) | <15.75% | <7.75% |

For the first row remove up to u × n eyes, all passes or all failures. For the second add up to u × n unknown fellow eyes, all failing or all passing. Clip proportions to [0,1] and require a nonempty denominator. With complete pairs, the fraction of animals with at least one pass lies between q and min(1,2q). The fraction with both lies between max(0,2q−1) and q. Requiring the CFA lower bound to exceed the EAU upper bound gives cutoffs c−2e and 2c−1−e for the first row, half these values for the second, using c=0.665 and e=0.175. These are sufficient conditions. Exceeding one does not prove reversal.

A change in the reference could change which observations pass. No bound here addresses that source of uncertainty. Retrieve the original amplitudes and concurrent controls before attributing a change to disease. Verify the side, day, recordability and technical verdict for each trace.

**Invented reversal.** Use 12 eyes in each group, with eight passes in CFA and two in EAU. In CFA the only complete pair has two failures. In EAU it has two passes. The ten remaining eyes in each group are singletons. Both recorded-eye comparisons give 8/11 versus 1/11. Keeping just the complete pair gives 0 versus 1. Assign all missing CFA fellows failures and all missing EAU fellows passes. The at-least-one comparison becomes 8/11 versus 1, and the both-eyes comparison 0 versus 1/11. These invented counts demonstrate reversals. The study denominators remain unknown.

Run `python -B -S bounds.py` here. The [check](bounds.py) independently enumerates 19,291 allocations by counts of passing, mixed and failing pairs and remaining single eyes through n=24. It checks the fixed-count extrema, missing-eye bounds and both reversals.
