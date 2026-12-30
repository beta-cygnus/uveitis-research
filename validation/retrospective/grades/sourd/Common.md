# What if the dark-to-light correction is shared across animals?

**The extra restriction matters.** Under the most permissive repeat and rounding choices here, the largest required residual factor for the two separate animals is 1.128 for b and 1.113 for estimated peak P. One common ratio of signal multipliers across animals raises those factors to 1.204 and 1.298. The stricter result compares **NHP1 left with NHP2 right**. It does not establish a larger difference between fellow eyes or give two independent replications.

For each eye and response define Q as week 10 divided by baseline. Use DA10 (D) and LA3 (L), separately for b and for P = b + signed a under the shared-trough convention. Positive Q is required. Fit Q as an unrestricted positive eye multiplier times a positive response multiplier times a residual between 1/g and g. The table gives the minimum g, rounded to three decimals. Only the final column shares the response multipliers across animals.

| Endpoint and choice | NHP1 | NHP2 | All four eyes, common response multipliers |
|---|---:|---:|---:|
| b, instrument summaries | 1.075 | 1.183 | 1.258 |
| b, numbered repeats | 1.041 | 1.133 | 1.209 |
| b, repeats with display rounding | 1.036 | 1.128 | 1.204 |
| P, instrument summaries | 1.091 | 1.220 | 1.392 |
| P, numbered repeats | 1.058 | 1.130 | 1.313 |
| P, repeats with display rounding | 1.048 | 1.113 | 1.298 |

## Why the fourth root appears

Let X = Q_D / Q_L for each eye and let k be the dark-to-light ratio of the response multipliers. Each X must be between k/g² and kg². Thus g⁴ must be at least the largest X divided by the smallest X. Equality is attainable. Choose k as the geometric mean of the two extremes, use response multipliers k and 1, and set each eye multiplier to √(Q_D Q_L / k). The resulting two residuals are √(X/k) and its reciprocal. If errors applied independently to each date's amplitude instead, the required factor per date would be √g.

For each eye [ratio_check.py](ratio_check.py) enumerates 16 choices of numbered repeats for the two dates and two responses. Each a and b come from one row. Allowing half the last displayed digit on each component gives one positive interval per choice. The endpoint checks also allow the mean of the two underlying repeats to round to the displayed summary. The minima are for the closed rounding intervals. A particular tie-breaking rule could make an endpoint a limiting value.

Take H as the largest of the four eyes' smallest possible X values, and J as the smallest of their largest possible values. Here H > J. The code verifies that every eye has an actual repeat interval meeting [J,H], so H/J is attainable as the minimum spread without interpolating across missing choices. In the stressed case J/H equals 1018352945/2138494554 for b and 379234856/1074887155 for P. For either endpoint the limiting eyes differ between animals.

The numbered rows need not correspond across eyes. As a sensitivity check, requiring the same index in both eyes within a panel and date still attains the four-eye bounds. The separate stressed b minima then rise to 1.055 and 1.153, and P to 1.069 and 1.124. b and P are separate fits that can select different records. A factor allowed to vary freely by eye **and** response would fit any positive Q with g = 1.

## Source context

[Sourd et al., Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC13148909/#sec2.1) already describe unequal light-adapted declines in NHP2, greater in the right eye for both b and flicker. [Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13148909/#fig2) localizes a later outer retinal finding in that animal to the left eye. A regional finding cannot establish the cause of a full-field response in either eye. The authors saw no clinical opacity, but light transmission remains unquantified. Exposure differed by animal and side, and recording differences by eye and stimulus remain possible. The four-eye model adds an assumption about comparability.

Run `python -B -S ratio_check.py` beside [records.csv](records.csv). Calculations use fractions before displaying roots. See [the independent reading check](Check.md) for source attribution and timing limitations.
