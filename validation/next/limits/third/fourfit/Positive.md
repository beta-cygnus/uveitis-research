# Can all the peaks stay above baseline?

**Yes, with the first reading and a rounding allowance for the printed b means.** The following constructed assignment keeps one recording gain per mouse at both visits. Every measured and corrected a, b and P = b−a is positive. The result is extremely sensitive to the chosen precision. It does not establish the original records' identities, gain history or peak signs.

| Week | Absolute shift, µV | Smallest a or b, µV | Smallest P, µV | Signal-share variation, R | Signal-share variation, V |
|---|---:|---:|---:|---:|---:|
| 8 | 9.886132 | 56.04 | 40.45 | 0.165956 | 0.256366 |
| 12 | 19.996558 | 24.42 | 79.13 | 0.137390 | 0.127572 |

Minima cover all 20 eyes before and after adjustment. Variation is half the sum of absolute differences between normalized shares of final measured a and P. **This example exceeds 0.181 in V at week 8.** There is no upper limit on variation in this test. The earlier variation-limited example allowed gain to change by visit.

[How dissimilar the two signals must be](Shares.md) gives a necessary condition for the one surviving allocation.

## Why the original precision matters

The [published means](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) appear to one decimal place in Results P21. At week 8 use candidate means −101.2500001 and +6.6500001 µV. They round to the printed −101.3 and +6.7 µV. The two shifts from the printed values are opposite and each is only 0.0000001 µV inside the half-unit rounding limit. Use the printed week-12 values exactly. These extra decimals specify the construction. They convey no measurement precision.

With the same conventions as the [signed example](README.md), the largest dot or endpoint displacement is 3.99998 pixels. The two groups share the same axis per panel, and the recorded zero is checked. Every predicted five-mouse mean ± SEM cap lies within four pixels of its corresponding recorded cap, with the closest to the boundary at 3.999952 pixels. The worksheet claim is restricted to these checks. It does not survive demanding that both dot readings agree with this assignment. One week-12 R a dot is 5.99998 pixels from its second reading. A separate visual estimate of the −50 µV intermediate tick in that panel also differs from this grid by approximately 4.092 pixels.

## Exact reproduction

Run `python -B -S positive.py` here, or pass `--root PATH` for the repository root. Add `--json` to export 40 synthetic records for independent checking. The [verifier](positive.py) uses standard Python and the four source tables named in the [signed example](README.md). All pass or fail decisions use rational arithmetic.

* Use the bilateral control means at +0.3 from Mdx ranks 5, 6, 14, 15, 1 in R and 9, 7, 10, 11, 12 in V. Assign the same starting means to both synthetic eyes in each mouse. Within each group and date the a and b dot permutations assign every dot once. Consecutive entries form a pair. The weeks share the mouse and eye slots.
* Set reciprocal gain h to 1.1499999 in R ranks 5, 6, 14, 15 and V rank 9. Give the other V mice h = 1/1.15 + 0.0000001. Solve the week-8 P equality for R rank 1, giving h ≈ 0.86986009. Use that same h at week 12. To meet the second P equality, move two R b markers by equal and opposite amounts, preserving their mean.
* At each date solve the remaining a equality using h(w−u) in R and h(w+u) in V for both measured waves w. Recheck the two differences in corrected group changes independently. Both are exactly zero.

These are selected numerical possibilities in archival measurements. Unrounded amplitudes, the original calibration records and actual eye keys would replace these assumptions. Control summaries adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) through reassignment, averaging and sensitivity analysis.
