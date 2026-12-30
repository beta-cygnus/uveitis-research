# Can the exclusions be checked without a floating-point search?

**Yes.** At +0.3 log cd·s/m² every tested control assignment would need a net trough allowance above 20 µV, even if each group could have a different gain between 1/1.20 and 1.20 at each visit. At −0.7 a smaller allowance can be enough. The [control recordings](../scales/README.md) give examples of starting levels. They cannot establish a gain or amplitude limit for [Shayan](../Contrast.md).

This independent check uses exact fractions and integers. It reads the chart and controls directly. It shares no polygon code with the [fast scan](../population.py).

## Both visits under the same assignment

Each row uses 6,070,680 ordered pairs of disjoint groups of five control mice, G = 1.15 and the first chart reading. Both weeks must fit. Each separate test allows its own gain choices and no additive error. The joint test requires one gain and one signed trough error per group at each date for both waves. U bounds each net error in µV.

| Control level | Chart | a and b separately | a, b and b−a separately | Joint U=15 | Joint U=20 |
|---|---|---:|---:|---:|---:|
| +0.3 | Nominal | 6,070,680 | 408,885 | 0 | 0 |
| +0.3 | ±4 px | 6,070,680 | 1,457,384 | 0 | 0 |
| −0.7 | Nominal | 3,850,046 | 222,350 | 6,508 | 222,350 |
| −0.7 | ±4 px | 3,863,183 | 1,224,924 | 1,224,924 | 1,224,924 |

The control levels reuse the same mice. These are counts of constructed assignments. They provide no sampling probabilities. [The main analysis plan](../PopulationPlan.md) covered +0.3. The adjacent level and certificates here are exploratory checks.

## A bound covering the entire gain range

Let x and y be the reciprocal gains in R and V. For any endpoint with starting group means R,V and chart changes r,v, define

```
D = (1−x) R + (y−1) V + y v − x r.
```

In a feasible fit D for P = b−a is zero because the shared trough cancels. D for a must equal y uV − x uR, with each absolute u at most U. Therefore, for **any** multiplier λ,

```
−U ≤ (D_a − λ D_P) / (x+y) ≤ U.
```

To upper-bound the middle term, give each mouse a score a−λP at baseline. Sort these scores against five copies of 1−x, five copies of y−1, and zeros for unused mice. Sum the paired products and divide by five. This maximizes the baseline part over every disjoint split by the rearrangement inequality. At the same gain pair, maximize the chart term (1+λ)(y v_a−x r_a) − λ(y v_b−x r_b) across the allowed corners, keeping common tick locations within each chart. The weighted mean is linear in each dot and fractional-linear in either tick. For a fixed assignment and chart the normalized expression is linear fractional in x and y with positive denominator. The four gain corners suffice.

[proof.py](proof.py) uses fixed, post hoc λ values for each panel and week. The following necessary lower limits on U are rounded **down**, taking the weakest result across all four panels and both readings. They hold for the ±4 chart and all smaller allowances, including nominal, and all G ≤ 1.20.

| Level | Week | Necessary U, µV |
|---|---:|---:|
| +0.3 | 8 | ≥20.447 |
| +0.3 | 12 | ≥22.415 |
| −0.7 | 12 | ≥5.430 |

One date suffices to rule out a two-date fit. This proof does not assume the maxima on the two days come from the same split.

[Direct enumeration](count.py) separately checks the table. The peak equality defines a segment within the gain box. The normalized b residual ranges between its values at the segment ends. At −0.7 and ±4, one fixed chart corner per date attains the peak-only count even when both waves must agree at U=15. The corner maximizes the a contribution and minimizes the b contribution at the opposing gain limits. This is an exact lower construction meeting an upper bound. It ignores SEM restrictions, as does the scan.

## Equal starting means alone cannot rule out gain

Suppose both groups share starting means A and B for a and b. Let the later means be positive and U=0. Equal corrected changes imply that the two ratios of final group means agree. Equivalently,

```
A = (B + r_b) (v_a − r_a) / (v_b − r_b) − r_a.
```

At nominal coordinates the week-12 b difference is positive and the a difference negative. No positive gain can remove both. With ±2 pixels the lines for A at weeks 8 and 12 still cannot intersect at a B permitting gains with G ≤ 1.20. With ±4 pixels the reading-1 lines and gain range require approximately 346.48 ≤ B ≤ 380.92 and A ≤ 54.28 µV. Reading 2 requires B ≤ 355.87 and A ≤ 51.17 µV. Neither reading permits G below 1.1772. These are necessary conditions. Every bilateral mean a in the two selected control levels exceeds 54.28 µV.

**A counterexample outside those control scales.** [equal.py](equal.py) constructs one measurement set within the first reading's ±4-pixel boxes with A = 52, B = 347 µV and G = 1.20. R gain is 0.83333 at both dates, V gain approximately 1.19963 at week 8 and 1.06992 at week 12. No offset is needed. Both published b means at each date are preserved exactly and every SEM cap lies within 3.96 pixels. The synthetic eye starts are fixed across dates and all wave amplitudes are positive. This demonstrates a mathematical possibility without estimating its plausibility in the actual experiment.

Run `python -B -S proof.py`, `python -B -S equal.py` and `python -B -S count.py` here. Each accepts `--root PATH` to the project. Derived summaries adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) with bilateral averaging, reallocation, subtraction and sensitivity calculations.
