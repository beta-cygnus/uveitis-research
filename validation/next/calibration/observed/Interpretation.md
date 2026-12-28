# What must vary besides the shared trough?

**Moving the trough alone cannot make any of the eleven profiles fit one gain across all four strengths.** This remains true if the trough can move by an arbitrary amount at each visit and step. The [ten fits at 10%](README.md) allow the two recorded distances to deviate separately from their fitted values. Treating that allowance as uncertainty in the trough alone would overstate what the model can explain.

This is a post hoc negative control on the [printed right-eye reports](../../pig/printed.csv), dark steps 3–6. It assumes comparable input, one positive gain per eye and the [stated marker directions](../../pig/audit/README.md). The animals are from a separate ocular safety study. No tolerance here is an instrument estimate.

## What cancels?

With reference N, trough T and peak P, the two magnitudes are A = N−T and B = P−T. Adding the same displacement to both leaves D = B−A = P−N unchanged. The shared-offset model therefore requires D₁ = g D₀ at each step. The four later-to-earlier ratios must agree exactly if there is no other error.

For example, in B435 the ratio at step 3 is 188.77/20.54 ≈ 9.19. At step 5 it is 120.06/133.05 ≈ 0.90. Changing only T cannot reconcile those values. All eleven eyes fail this exact check under each of the four [reference conventions](README.md). The conventions reuse the same recordings.

## How much separate variation allows a fit?

Retain arbitrary shared offsets per step. Allow each measured A and B at both visits to vary separately within ±e of its own fitted value in relative terms. This is a set of possible values without a probabilistic independence assumption. The table gives strict lower and upper bounds on the minimum e in percent. The step pair is sufficient for failure at the lower endpoint. All four steps fit at the upper endpoint.

| Right eye | Lower % | Upper % | Conflicting steps |
|---|---:|---:|---|
| B416 | 5.2025 | 5.2026 | 6 and 3 |
| B417 | 2.9841 | 2.9842 | 3 and 4 |
| B426 | 8.5215 | 8.5216 | 3 and 4 |
| B428 | 1.4079 | 1.4080 | 3 and 6 |
| B433 | 2.5612 | 2.5613 | 5 and 3 |
| B434 | 5.9577 | 5.9578 | 3 and 4 |
| B435 | 25.3223 | 25.3224 | 3 and 5 |
| B438 | 8.4218 | 8.4219 | 6 and 3 |
| B439 | 3.2029 | 3.2030 | 3 and 4 |
| B449 | 9.1114 | 9.1115 | 3 and 5 |
| B450 | 2.1637 | 2.1638 | 5 and 3 |

**Check the reference and peak marks as well as the trough.** These are compatibility limits in a model that allows separate deviations. Other restrictions on the errors may exclude fits. The data cannot allocate differences to individual markers, verify recording quality or identify the cause. Extra decimal places locate mathematical boundaries only.

## Check the arithmetic

For S = A+B, the fitted difference ranges from (D−eS)/(1−e²) to (D+eS)/(1−e²). At each step intersect the later interval with g times the earlier interval. The denominator cancels. A common gain must satisfy g(D₀+eS₀) ≥ D₁−eS₁ and g(D₀−eS₀) ≤ D₁+eS₁ at every step. All observed D are positive here. When D₀−eS₀ ≤ 0 the second inequality supplies no upper bound. Conversely, any point in a difference interval is attainable with some pair of positive fitted magnitudes. If the differences scale by g, the required additive shift is the same for both waves.

Run `python -B -S difference.py` here. The [checker](difference.py) independently joins the three source tables, checks 77 saved gain comparisons and brackets 44 minima with exact fractions. A strict conflict excludes each lower endpoint. Interior gain and offset intervals at each upper endpoint show a slightly smaller allowance would also work.

Derived from the Czech Academy of Sciences, Institute of Animal Physiology and Genetics, [Full-field electroretinography data](https://doi.org/10.5281/zenodo.15130305) (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This calculation pairs printed values and tests alternate references without distributing waveforms.
