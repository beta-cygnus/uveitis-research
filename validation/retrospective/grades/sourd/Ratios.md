# Can a change of scale in each eye and each response explain the pattern?

**A separate positive multiplier for each eye and a separate multiplier for each response still leave a discrepancy.** The question is whether those two sets of multipliers alone can reproduce the observed pattern. This is a sensitivity analysis of the [Oxford recordings](README.md), developed after reading them. It makes no biological attribution.

## What survives separate multipliers?

For each response in each eye, Q is week 10 divided by baseline. Use only positive values. Compare the ratio Q(left)/Q(right) for DA10 with that ratio for LA3. Divide the former by the latter. Any eye multiplier shared across responses and any response multiplier shared across eyes cancel in that double ratio. A value of 1 would fit this model exactly. The two eyes need not have identical baseline levels.

| Animal | Signal | Double ratio of printed summaries | All numbered choices and rounding | Minimum extra factor g |
|---|---|---:|---:|---:|
| 1 | b | 0.750 | 0.647–0.867 | 1.036 |
| 1 | Peak P | 0.706 | 0.598–0.828 | 1.048 |
| 2 | b | 0.510 | 0.425–0.619 | 1.128 |
| 2 | Peak P | 0.451 | 0.322–0.652 | 1.113 |

P is b + signed a under the [trough convention](Markers.md). Results for P and b share measurements. Fit each separately. The table permits different numbered repeats per eye and signal while keeping a and b together. Each observation can move half a displayed unit in its last place. These ranges reflect the display and choice of repeated measurement, with no allowance for other errors.

For instance, in animal 2 the week-10-to-baseline change ratio for LA3 b is 1.71–2.01 times as large in the left eye as in the right eye. For DA10 b that left-to-right comparison ranges from 0.85 to 1.06. The stronger finding is the **difference between responses**. The DA10 data alone permit either ordering of the eyes.

If each Q can also have its own multiplicative deviation between 1/g and g, a double ratio can reach down to 1/g⁴. When its maximum U is below 1, g must be at least U raised to −1/4. This limit is achievable for the selected pair by putting opposite deviations on its two diagonals. For separate bounds on both date amplitudes instead, use the square root of the listed g. [Independent replay and a stricter cross-animal check](Common.md) account for individual repeat combinations.

A setup or disease change specific to one eye and one signal can fit these positive ratios without restriction. These factors are **not measured gain limits**. They do not identify an optical or inflammatory effect. [Equipment comparisons in another cohort](../../erg/Rosenberg.md) illustrate why different responses can require different calibration.

## An explicit reporting check

The [paper's Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC13148909/#sec2.1) discuss a 30% reference for amplitude change. Use that number only to audit the wording here, without applying it to other studies, P, medical decisions or trace acceptance. At a strict absolute change greater than 30%, four of 20 displayed comparisons always cross it, five depend on the selected repeat and rounding, and eleven never cross it. The 20 comprise four eyes with four b-wave measures and the displayed flicker amplitude each. The four stable crossings are DA0.01 in 1R and 2L plus LA3 and flicker in 2R.

Run `python -B -S ratios.py`. [All comparisons against LA3](ratios.csv) include DA3 and the other displayed responses where applicable. Factor values of 1 outside the four rows highlighted above only indicate overlap under the interval calculation. [Source and license](Methods.md)
