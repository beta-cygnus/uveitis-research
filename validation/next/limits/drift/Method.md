# Checking the temporal restrictions

[Interpretation](README.md) · [Source and weighting](../Contrast.md) · [Implementation](drift.py)

Run `python -B -S drift.py` and `python -B -S caps.py` in this folder, in the full project. Both use exact fractions with rounding only for displayed tables. These checks follow the [Bristol example](../clinic/README.md) and are exploratory. The ratio bound does not transfer any amplitude or calibration between studies.

## A projection that removes starting levels

When each arm has one positive gain, its multiplier lies in [1/G,G]. Therefore q = gV/gR lies in [1/G²,G²]. With x = q/(1+q), form the projected change z = (1−x)v − x r. At each week z covers an interval with endpoints given by the smallest and largest linear functions of x across the [joint chart corners](../contrast.py). Each corner shares the axis between the series. The chart values vary continuously over the allowed coordinates, so a single interval suffices for a fixed reading. We evaluate the two readings separately.

Write L for the largest lower endpoint over visits and H for the smallest upper endpoint. The gap D = L − H must be nonpositive for all visits to admit the same projected change at the **chosen** x. This condition alone does not check starting amplitudes or a physical mechanism. In [ratios.csv](ratios.csv), the overlap columns report only the q range passing this condition. A constant common gain needs q = 1, and can then exploit unconstrained starting imbalance for any G > 1. “Paper” uses reported b means where possible, retaining ±0.05 µV at nonzero pixel allowances. “Chart” ignores those printed b constraints. Week 10 always uses the chart.

We obtain the lower and upper envelopes by sorting slopes and keeping successive crossing points. Within each piece we split again at crossings between weeks, between bounds, and at x = 1/2. The gap is affine on every remaining piece. Midpoints are recomputed directly. The script verifies that each reported overlap is contiguous. A second check at ±2 maximizes the two-week ratio directly across chart corners without a gain cap. Its denominator is positive, so the ratio has endpoint extrema in each mark or tick coordinate. It verifies the limiting projection against week 10.

If r and v each have an additional independent net error bounded by E µV at each visit, each projected endpoint moves by at most E. Hence at any x we require 2E ≥ D. The table gives half the smallest positive gap, or zero if overlap is possible. This is deliberately permissive. Correlated errors could allow less movement.

## A fixed ratio with a moving common scale

The gains may vary with week while q is fixed. The peak equality gives

```
z = (2x−1) XR + [(1−x) gV − (1−x)] (XV−XR) .
```

The allowed width of (1−x)gV is W = G min(x,1−x) − max(x,1−x)/G. This follows by imposing the same reciprocal cap on gV and gR = gV/q. Any positive separation D between the projected intervals requires W |XV−XR| ≥ D. Minimize the positive part of D/W over x, taking zero if the projections overlap. Each branch is fractional-linear and its extrema occur at the ends. A zero-width gain range cannot cover a positive gap. The resulting necessary floor ignores the intercept constraint and can be loose. The common-by-visit floor follows separately by dividing the largest lower bound on v−r by G−1.

For a constructive example with ratio G set k = v − G r and choose the two starts as min(k)/(G−1) and max(k)/(G−1) over the three visits. Set gV = 1 + [k − min(k)]/(XV − XR) and gR = gV/G. The solver verifies positive final peaks and the original two corrected changes directly.

## A four-pixel fit and its limits

[The cap check](caps.py) moves all ten markers in each series together, sharing the axis across the groups. It uses the caption’s complete bilateral averaging and ordinary SEM of five hypothetical mouse means. The published b values at weeks 8 and 12 may move by 0.049 µV in the displayed rounding interval. The script enumerates candidate pairings of the two eyes per mouse until one keeps **both** SEM endpoints within four pixels. [Rank pairs](witness.csv) are local to each column. They are arbitrary examples and do not reconstruct study identities. The construction gives separate possible charts for the two readings.

For a necessary tighter check, the mean pixel ordinate must lie within four pixels of the displayed SEM midpoint and also in the allowed average interval of the ten individual dots. Intersect those conditions. In the two-reading variant, intersect each dot’s own boxes across readings before averaging. At the steepest allowable axis, take the smallest possible contrast at week 8 and largest at week 12. A positive difference excludes a common constant gain. Allowing one-decimal rounding reduces the difference by up to 0.20 µV across four reported b means. The printed point estimates alone are not exact source data.
