# A barely feasible fit can require an extreme baseline ratio

**At an additional 13 µV allowance, one eye would need a baseline b-wave amplitude at least 107.85 times its a-wave magnitude.** A verified upper bound of 10 on that ratio for every eligible eye would instead require at least 14.8036 µV of extra allowance. The numbers illustrate how to check existing records. We have no measured baseline ratios or calibrated error limits for these eyes.

This post hoc check concerns only the **largest plotted week-10 a-wave change** in the first display of [Shayan et al., Fig. 4B](https://doi.org/10.1016/j.exer.2026.111312). Use the [two-visit assumptions](Contrast.md), positive a-wave magnitudes, ten linked eyes at weeks 8, 10 and 12, C=300 µV and U=20 µV. Start with ±2 source pixels per marker and axis tick, then allow an additional ±d µV on that **one change** as in [the missing-link analysis](Loss.md). Keep the other markers within their chart boxes.

## What would a measured ceiling exclude?

Let R be a common finite upper bound on B₀/A₀, the week-0 trough-to-peak amplitude divided by the positive baseline-to-trough magnitude **within each eye**. Under the chart model there is a complete fit exactly when both conditions hold.

* R ≥ 11924/3973 ≈ 3.00126.
* d ≥ 31360/2447 + (49360/2483)/R µV.

| Extra d, µV | Smallest compatible ceiling R, approximately |
|---:|---:|
| 12.82 | 4,615.21 |
| 13 | 107.86 |
| 15 | 9.10 |
| 20 | 3.00126 |

As d falls toward 31360/2447 µV, the required ratio diverges. The strict switch in [Loss.md](Loss.md) relies on permitting arbitrarily large ratios. A cap of 5 would instead require d ≥ 16.7915 µV, rounded down. Even an untrusted week-10 marker cannot rescue a ceiling below 11924/3973 in this model.

**Archive decision.** Obtain accepted, paired wave amplitudes from the same eye and baseline trace set. Include their uncertainty. If the week-10 eye is known, its own upper ratio bound can rule out the near-threshold construction. If it is unknown, check every possible eye. A ceiling above the boundary allows some invented baselines. It does not establish a fit to the actual ten ratios. A near-zero or unreliable a-wave may prevent any useful upper bound. Do not transfer ratios from another population.

## Why these are exact chart limits

1. **Week 8 places a floor on the ceiling.** In the [notation of Contrast.md](Contrast.md), nine y are at most −N. At least one must pair with an x no smaller than L, the second-largest lower endpoint for x. For that pair y<x, and both changes after subtracting u are negative. Its ratio (u−y)/(u−x) is at least (20+N)/(20−L) = 11924/3973.
2. **Week 10 forces the divergence.** Let m be the lower endpoint of the maximum x before adding d, and n the largest y upper endpoint. Write D=m−20 and E=20−n. For d≤D+E/(11924/3973), x≥m−d>n. Zero gain change cannot fit unequal changes. A positive gain change needs A₀/B₀≥(m−d+20)/(n+20), which exceeds the week-8 upper bound (M−20)/(N−20). With a negative gain change, u>x and therefore d>D. Now B₀/A₀=(u−y)/(u−x)≥E/(d−D). The minimum uses u=20, x=m−d and y=n.
3. **A construction meets both limits.** At d=D+E/R assign that eye x=20−E/R and y=n at week 10, with u=20. Use its two other visits at their plotted centers. [The replay](ratios.py) checks one common marker assignment for both readings, using shared tick translations within each axis and verifying the other nine trajectories by exact polygon intersections. Every constructed eye also has B₀>A₀. For t=A₀/(A₀+B₀), taking A₀+B₀=C+(U+1)/min(t,1−t) ensures a positive gain and positive later magnitudes.

Run `python -B -S ratios.py` here. No summary means, SEMs or actual identities are enforced. The sharp limit belongs to the stated marker model. It cannot diagnose a recording error or tissue change.
