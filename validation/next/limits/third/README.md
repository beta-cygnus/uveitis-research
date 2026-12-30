# Does the middle visit change the decision?

**Retain per-mouse gain history before requesting another group average.** The week-10 chart admits both [previous hypothetical rosters](../mixedwitness/Dots.md) if gains may change at each visit. In those same examples, the week-8 and week-12 values already force at least one mouse's gain to move. A recorded bound on that movement could reject a proposed recording explanation. A device setting alone cannot verify a bound on the full recording chain.

These are deliberately constructed sensitivity tests. The [control panel](../scales/README.md) supplies hypothetical starting values. Neither the original roster nor its calibration is known. The calculation cannot tell whether gain changed in the study or what caused the observed contrast.

**[Four-pixel follow-up](Edge.md).** The [signed construction](fourfit/README.md) holds gains fixed at weeks 8 and 12 with exact printed b means. The [positive construction](fourfit/Positive.md) needs rounding freedom. Both use reading 1. [Using both measured control sides](Paired.md) checks all 1,024 orientations of each example. The [separate error analysis](Peak.md) asks what changes if the positive peak or baseline can move independently of the trough.

## Adding week 10

Keep each prior roster, all starting values and the selected week-8 and week-12 pairings. For week 10 the [Shayan paper](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) supplies a plot without a printed b mean in Results P21. Use [reading 1](../../shayan/marks.csv) for both waves. Compare two versions with the same hypothetical week-10 assignments and fixed ticks. The second moves every a dot down one pixel in R and up one in V. Neither changes the b coordinates.

| Panel | G | Week-10 a movement | Max variation | Working shift, µV | Largest cap error, px |
|---|---:|---:|---:|---:|---:|
| DMDnull | 1.20 | 0 px | 0.118068 | 1.229 | 1.879 |
| DMDnull | 1.20 | 1 px | 0.117952 | 0 | 2.679 |
| Mdx | 1.15 | 0 px | 0.126202 | 0.362 | 3.080 |
| Mdx | 1.15 | 1 px | 0.126439 | 0 | 3.080 |

The shifts are sufficient examples. The one-pixel result concerns week 10 only. The other two visits keep their earlier nonzero terms. Each simulated mouse has one reciprocal gain h at a visit for both eyes and both waves. The ten synthetic eyes per group have positive measured and adjusted a and P = b−a. Variation is the larger of the groups' total variations between the shares of measured a and P contributed by the eyes. Both earlier limits, 0.1198 and 0.1268 respectively, are preserved.

[third.py](third.py) assigns all ten dots once in each group and wave, pairing consecutive slots into five synthetic mice. It checks vertical zero and mean ± SEM caps against the [chart readings](../../../../errors/centres.csv) within four pixels using the same five-pair convention as before. It selects a common corrected P change. Raising h in opposite orders of mouse a/P produces two attainable a changes in each group. Interpolation keeps the P change fixed. Where these examples need a shift, opposite signed offsets bridge the chosen a difference. The checker verifies the corrected a and b equations directly.

## If gain must stay fixed

[history.py](history.py) tests weeks 8 and 12. Reciprocal gains can differ between mice but each lies in [1/G,G]. Each mouse must keep one reciprocal gain across both eyes and both follow-up dates. These exclusions do not cover a separate gain per eye. Each eye can have a different signed trough term at each date with absolute value at most 20 µV, shared by its two waves.

| Selected earlier dot assignment | Residual lower bound, µV | Necessary maximum change in reciprocal gain |
|---|---:|---:|
| DMDnull, G = 1.20 | 14.7148 | ≥0.02535 |
| Mdx, G = 1.15 | 13.0015 | ≥0.02193 |

Lower bounds are rounded down. Reciprocal gain changes are absolute differences in h = 1/g. They apply to those exact hypothetical dot assignments. Changing a pairing can change the required movement.

The [movement bounds for every split](Movement.md) give a weaker universal requirement of 0.00928 at two pixels and 0.00104 at three, for G ≤ 1.15. These necessary conditions concern hypothetical assignments.

### Proof

Let s be +1 in R and −1 in V. Write Σ for the sum across the two groups of their within-group mouse averages. Let A and P be measured a magnitude and b−a averaged over each mouse's two eyes. Equal corrected P changes at week 8 require Σs(h₈P₈−P₀) = 0. Equal corrected a changes at week 12 imply Σs(h₁₂A₁₂−A₀) ≤ 20Σh₁₂. Define

```
B = Σ [h₈ {s(A₁₂−λP₈)−20} − s(A₀−λP₀)] .
```

If gains stay fixed then B ≤ 0 for any λ. More generally B ≤ max|h₈−h₁₂| × Σ|sA₁₂−20|. For the two selected assignments use λ = 1 and minimize B by choosing the less favorable endpoint for each coefficient independently. The two sums of absolute coefficients are 580.247 and 592.627 µV respectively. Dividing the exact positive margins by the exact sums gives the movement bounds above.

### Allowing every dot pairing

The following table gives lower bounds on B with fixed gains. A positive value excludes a fit. A nonpositive bound leaves the question open. Both chart readings use the original ticks for their respective panels, allowing each tick and dot to move by up to the listed amount. The two groups share their ticks. Week-8 printed b means can vary by ±0.05 µV. No SEM, positive-peak or variation restriction is needed for this exclusion.

| Roster scope at +0.3 | G | Pixels | λ | Reading 1, µV | Reading 2, µV |
|---|---:|---:|---:|---:|---:|
| Selected Mdx mice | 1.15 | 4 | 1.45 | +2.40 | +3.04 |
| Selected DMDnull mice | 1.20 | 2 | 1.80 | +3.70 | +4.33 |
| Selected DMDnull mice | 1.20 | 4 | 1.80 | −10.63 | −9.99 |
| Every DMDnull split | 1.15 | 4 | 2 | +12.50 | +13.21 |
| Every Mdx2cv split | 1.15 | 4 | 2 | +0.73 | +1.37 |
| Every Mdx5cv split | 1.15 | 4 | 2 | +14.59 | +15.30 |
| Every Mdx split | 1.15 | 2 | 1.45 | +6.38 | +6.97 |
| Every Mdx split | 1.15 | 3 | 1.45 | +0.72 | +1.30 |
| Every Mdx split | 1.15 | 4 | 1.45 | −5.01 | −4.43 |

At G ≤ 1.15 the two-pixel test and a post hoc intermediate test at three pixels exclude all 6,070,680 assignments. Tightening the allowance cannot undo an exclusion in another panel. At four pixels this check covers all assignments in three panels, plus the selected Mdx roster. No two-week fit means no three-week fit under the same assumptions.

For any fixed data B is linear in h. Count the mice at H = G versus L = 1/G in each group, covering 36 count pairs. For each pair minimize the baseline term by oppositely sorting the scores A₀−λP₀ and the coefficients s(h−1). For an entire panel include zero coefficients for unused mice. Minimize each chart term independently, which allows more freedom than a fixed eye key would.

* Both a terms have positive coefficients before multiplication by s. Pair the highest h with the lowest a changes in R and highest in V. Move all dots to the favorable edge of their boxes. Each shared tick enters a linear fractional expression with positive denominator, so only its endpoints are needed.
* For b at week 8, write each group's weighted mean as its mean reciprocal gain times its printed mean plus a correction. This correction equals (H−L)/10 times the sum of the n centered changes assigned to H. Choose the n most favorable markers. When each ordinate can move by e pixels, their centered sum can move by at most 2e n(1−n/10) pixels. Multiply by the largest possible voltage per pixel. Allow printed rounding separately. This conservatively relaxes the requirement that the same ticks and dots determine both quantities.

Run `python -B -S third.py` and `python -B -S history.py` here. Both use the [earlier chart verifier](../mixedwitness/dots.py) and standard Python. Optional `--root PATH` points to the repository root. The scripts compare rational values exactly before rounding for display. Chart assignments, gain limits and multipliers were selected for sensitivity analysis. Control summaries adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) through averaging, allocation and modeling.
