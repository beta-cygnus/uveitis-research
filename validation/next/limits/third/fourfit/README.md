# Does a four-pixel tolerance permit a fit with fixed gains?

**Yes, if the b-wave peak can remain below the pre-flash baseline.** In this deliberately selected Mdx example each mouse has the same gain in both eyes and at weeks 8 and 12. A single net trough shift within each group and date acts on both waves. Both groups have identical corrected changes in a and in b at each date.

| Week | Absolute shift, µV | Smallest a or b before or after correction, µV | Peaks below baseline |
|---|---:|---:|---:|
| 8 | 9.815408 | 56.12 | 2 of 20 |
| 12 | 19.993157 | 24.44 | 0 of 20 |

Both week-8 exceptions belong to the synthetic R slot using rank 16. Their signed peaks P = b−a are −31.92 and −49.13 µV. All measured and corrected a and b magnitudes are positive. **A nonnegative peak assumption would exclude this example.** The interpretation of P contributions as probability shares cannot be applied to that group.

The solution is close to the chosen boundaries. The largest discrepancy at an SEM cap is 3.99749 pixels. The week-12 shift is within 0.007 µV of the 20 µV cap. This construction uses only the first dot reading. The week-12 R a dot at row 1487 moves to 1490.995, which is 5.995 pixels from the corresponding second reading. These are sensitivity calculations with anonymous marker assignments and hypothetical starting values. They do not establish that these gains, negative peaks or eye links occurred in the study.

**Additional grid check.** The original calculation checks the axis endpoints and the recorded zero. At week 12 it places the intermediate −50 µV tick at row 1540.305, about 4.087 pixels from a separate visual estimate for this a panel. Run `python -B -S check.py --interior` to move the upper tick down 0.18 pixel and lower tick down 0.02 pixel, then recompute the two b dots and shift. This gives a week-12 shift of 19.99778 µV and discrepancies below four pixels at the additional estimated rows 1482.348, 1544.392 and 1606.348 for 0, −50 and −100 µV. These subpixel estimates are a post hoc sensitivity check on the same display.

## How to verify

Run `python -B -S check.py` from this folder in the repository, or pass `--root PATH` for the repository root. Add `--json` to emit the 40 synthetic eye-visit rows as exact fractions. The [standalone verifier](check.py) uses only Python's standard library and four repository tables.

* Use the +0.3 log cd·s/m² bilateral control means from `validation/next/limits/scales/scales.csv` as the starting levels for both eyes in each synthetic mouse slot. R uses ranks 5, 6, 7, 15, 16. V uses 9, 14, 10, 11, 12. No recorded keys connect these controls to the chart.
* Use the first reading in `validation/next/shayan/marks.csv`, with both groups sharing each wave's axis at a date. The two ten-digit strings per group and date select a and b dots respectively, indexing the original columns from zero. Consecutive slots are paired. Require each dot and axis endpoint within four vertical pixels. Require the implied zero and both mean ± SEM caps within four pixels of `errors/centres.csv`. Compute SEM on the five bilateral changes and compare squared bounds exactly. Use the printed b changes in `mouse/means.csv` without a rounding allowance.
* Define h as reciprocal gain in [1/1.15, 1.15]. Set h = 1.14999 in ranks 5, 6, 7, 15 and 9, and h = 1/1.15 + 0.00001 in ranks 16, 14, 10 and 11. Choose the remaining h, about 0.897273 in rank 12, to equalize week-8 P changes. Adjust two week-12 R b ordinates by opposite amounts of approximately 0.06515 pixel to equalize P changes at that date while keeping the printed mean.
* At each date use h(w−u) for R and h(w+u) for V. Solve u from the unshifted difference in a changes divided by the sum of the group mean reciprocal gains. Recheck both corrected differences in group changes with the same assigned eyes and weights.

The [Shayan manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) describes the summaries in P18 and P41 and the printed changes in P21. Control summaries adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) through averaging and reassignment.
