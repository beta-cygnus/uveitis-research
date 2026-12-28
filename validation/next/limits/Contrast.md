# What survives subtracting the shared trough?

The most useful comparison for [Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312) is the one the paper emphasizes. At weeks 8 and 12 the **reported dark-adapted b-wave changes** differed by 108.0 and 71.8 µV between groups. We asked whether the groups would still differ numerically after canceling the a-wave trough. They would under the stated measurement and weighting assumptions.

| Week | Published b difference | Reg change in peak above baseline | Vit change in peak above baseline | Vit minus Reg in peak change |
|---|---:|---:|---:|---:|
| 8 | +108.0 | −78.8 to −65.4 | +10.5 to +23.8 | **+81.6 to +96.3** |
| 10 | figure only | −74.8 to −19.8 | −16.5 to +38.5 | +27.2 to +90.2 |
| 12 | +71.8 | −66.5 to −53.0 | +8.9 to +21.9 | **+68.3 to +82.2** |

All values are µV. Changes are from week 0. Reg and Vit correspond to Reg-2.3 and Vit D-15. The ranges reflect two readings of one image and ±4 source pixels on dots and ticks, with printed b means retained to rounding at weeks 8 and 12. They are **reading uncertainty only**. The bounds for a difference are computed jointly because both groups share the chart axis. Subtracting opposite ends of the two displayed ranges can overstate the uncertainty.

## The practical implication

If the accepted trace is shared, a change in the marked trough by itself cannot create this separation in peak relative to baseline. At weeks 8 and 12 the group mean peak changes even point in opposite directions with the printed b means. If each initial mean peak is positive, **one common voltage multiplier acting on otherwise unchanged peaks** also cannot do this. That last statement allows no true change in either mean. A shared biological change with different starting levels or different recording gains requires a separate test.

The derived peak measures voltage at the b peak relative to the pre-flash voltage, **not the conventional b-wave**. It cannot establish selective protection, disease mechanism, statistical significance, retinal function in any one eye or the reason for a difference. The original paper addresses several other endpoints.

## Exactly what must be true

* Use the same pre-flash reference Z, trough T, positive peak P, stimulus and accepted trace set with identical weights. With positive a magnitude, b − a = (P − T) − (Z − T) = P − Z. Changing the peak, baseline or trial set would survive this subtraction. With a signed negative a, use b + a.
* Use complete bilateral contributions from five mice per series, as supported by the [manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml). Averaging the ten marks then equals averaging the five mouse means regardless of eye pairing. Between-wave pairing is irrelevant for this mean if the contributing eyes and weights match. It is essential for individual change and uncertainty across animals.
* On the chart alone the ±4 ranges for the adjusted contrast widen to +61.3 to +117.6 at week 8 and +53.6 to +98.0 at week 12. If one eye per group were missing and each mouse retained equal weight, a [constructed stress case](verify/README.md) could reverse both. The authors report no exclusions. Check the roster before extending this analysis.

[Full calculation](contrast.csv) · [Independent derivation and deletion examples](verify/README.md) · [Evidence on voltage scale](Gain.md) · [Original plan](PLAN.md)

Run `python -B -S contrast.py` and `python -B -S verify/means.py` here. For each panel the conversion from row to voltage has a positive denominator. Holding the other variables fixed, a linear combination of calibrated means is fractional-linear in either tick and linear in any dot. Its extrema occur at endpoints. The calculation checks all tick corners, sharing each axis across the two groups. Printed b values allow ±0.05 µV per group at positive pixel allowances and are achievable by translating dots within two pixels. SEM caps and pairing constraints are not used to tighten these ranges. A compatible group calculation is not a reconstructed data set.
