# Would a known 20% reduction be noticed?

**Only 4–7 additional eyes crossed a 20% decline cutoff after imposing a 20% reduction on second recordings.** Before the perturbation 4–6 of 25 already crossed. Afterward 10–11 crossed in total. For 14–15 eyes the imposed reduction still did not put them 20% below their own first recording. This is a sensitivity demonstration with one-week repeat measurements from ordinarily sighted rats. The change we imposed is known. The reasons the original recordings differ are unknown.

[Tang et al., Figure 2](https://doi.org/10.1007/s10633-025-10045-y) supplies 25 measured within-eye changes in dark-adapted 10 b-wave magnitude, one left eye per rat. The [source audit](../tang/README.md) compares the rank, scatter and agreement panels. This analysis is derived from those [25 ratios](../tang/ranks.csv). No animals are joined across panels. We checked the [absolute scatter measurements](../tang/pairs.csv) independently, leaving one unresolved location out. The [plan](../PLAN.md) was set after preliminary chart readings and before the perturbation results.

## Additional flags matter

For each eye let r be the second recorded magnitude divided by the first. Applying the same proportional reduction d to the second reading changes this to (1−d)r. The primary rule flags a ratio at or below 0.80. A 20% imposed reduction therefore flags exactly the repeats that had not risen above their first measurement. Only ratios originally in (0.80, 1] create a **new** flag. For example a repeat initially 25% larger ends equal to its first measurement after this perturbation.

| Imposed reduction | Total flagged out of 25 | Newly flagged | Newly flagged at chart centers |
|---:|---:|---:|---:|
| 0% | 4–6 | 0 | 0 |
| 10% | 8–10 | 2–6 | 5 |
| 20% | 10–11 | 4–7 | 5 |
| 25% | 13 | 7–9 | 8 |
| 35% | 16–19 | 10–15 | 12 |
| 50% | 22 | 16–18 | 17 |

Intervals reflect coordinate uncertainty, conditional on marker detection and the chart convention. Original and changed values for an eye share the same uncertain ratio. Compute the additional flags within that eye first. Subtracting unrelated count extrema could give impossible results.

## Alternate decisions at a 20% imposed reduction

| Source and rule | Repeats | Already flagged | Total flagged | New |
|---|---:|---:|---:|---:|
| Dark b, decline ≥20% | 25 | 4–6 | 10–11 | 4–7 |
| Dark b, below ±10% common-amplitude allowance | 25 | 5–6 | 10–13 | 4–8 |
| Dark b, below the second-smallest other ratio | 25 | 2 | 5–10 | 3–8 |
| Dark b, decline ≥20% using resolved scatter points | 24 | 4–6 | 10–12 | 4–8 |
| PhNR-B magnitude, decline ≥20% | 25 | 6–7 | 11–13 | 4–7 |
| PhNR-B, below the second-smallest other ratio | 25 | 1–2 | 3–4 | 1–3 |

The last two rows use the photopic negative response from baseline to trough. This secondary endpoint helps interpret sensitivity to the choice of wave in [Zhang](../zhang/README.md). All endpoints come from the same cohort. The uncertainty ranges describe each rule separately. Do not add them, compare unlinked ranks between waves, or use these counts as false-positive rates or external validation of a clinical threshold.

**Use in a Bristol review.** Retain unaltered repeats and report both original and additional flags. If the lab has only one response per visit, a change exceeding a nominal tolerance can still be ordinary between-session variation. Multiple strengths and compatible wave definitions let the lab ask a different question about a shared optical or recording explanation. No error rate, exposure estimate or calibration transfers from this cohort to diseased eyes.

## Calculation and checks

A stable positive magnitude with relative error bounded by 10% on each reading can have a ratio as low as 0.9/1.1. Only a ratio strictly below 9/11 fails in the **downward** direction. The earlier [both-direction test](../tang/README.md) also counted increases. The internal rank rule holds out one rat in turn, compares its ratio strictly against the second smallest of the other 24 original ratios and keeps those comparators unmodified. With distinct ratios exactly two unaltered records flag by construction. This comparison is unavailable for the 24-point scatter. It cannot establish specificity. Recomputing the internal rank comparator after reducing the whole session by one common factor would multiply both sides of each comparison equally and create exactly zero new rank flags.

Let t be the second smallest original ratio over all 25. When d is positive, a record below or at t will fall strictly below its held-out comparator. For every larger record the comparator is t. Before perturbation, a tie between the second and third smallest limits flags to ratios strictly below t. [The calculation](perturb.py) varies t over candidate endpoints and intervening cells, enumerates which two ratios can be smallest, and tests ties and joint extrema. The [independent check](check.py) instead counts feasible occupations of the relevant intervals. This allows simultaneous uncertainty in the reference and the held-out reading. Sorted rank bounds are themselves ordered, so sorting any feasible selection of values back into order preserves admissibility and the counts.

Run `python -B -S perturb.py` and `python -B -S check.py` here. Both verify the [66 scenarios](flags.csv) offline. Source coordinates and credit to Tang, Abbott, Allen and Luu (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), are in the [source note](../tang/README.md). The calculation uses digitized display values, not original raw records.
