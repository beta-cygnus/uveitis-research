# Does the result depend on one step?

**At a 10% allowance the B435 mismatch survives every single omission. At 20% it requires steps 3 and 5 together.** Review the original records for both. If one is missing, the sharper conclusion may no longer apply.

This post hoc check removes the same step from both visits and both waves in the [printed comparison](README.md). Keep its eleven right eyes and one positive gain per eye across the retained steps. Each cell gives the number compatible **without shifts / with unrestricted shared-trough shifts** out of eleven, at the stated relative allowance on each reading.

| Removed | 0% | 5% | 10% | 20% |
|---|---:|---:|---:|---:|
| None | 0 / 0 | 0 / 5 | 6 / 10 | 9 / 10 |
| 3 | 0 / 0 | 2 / 9 | 8 / 10 | 9 / 11 |
| 4 | 0 / 0 | 0 / 6 | 6 / 10 | 9 / 10 |
| 5 | 0 / 0 | 0 / 5 | 6 / 10 | 9 / 11 |
| 6 | 0 / 0 | 0 / 6 | 7 / 10 | 9 / 10 |

For B435 the shift cancels in B−A. At 10%, the gain intervals from steps 3, 4 and 5 are disjoint from one another. Any two of these three exclude a fit. Each pair containing 6 fits. At 20%, of the six possible pairs only 3 with 5 still excludes a fit.

**The cost of losing either step differs.** At 20%, without step 3 the least possible maximum shift is 2.574 µV. Without step 5 it is 381.854 µV. Step 3 forces a gain of at least 8259/1762. Even the lowest corresponding scaled step-6 starting b value exceeds its highest allowed later b value by that larger amount, `(8259/1762) × 178.71/1.2 − 252.96/0.8`. Retaining step 3 therefore matters more when judging compatibility against a shift limit between those two minima. Neither amount is an estimate of real error.

Run `python -B -S steps.py` here. The script independently intersects the allowed gain intervals for B−A and for the unshifted waves. All omissions reuse the same eyes. Device step labels cannot certify actual input, trace quality or physiological change. These results concern one minipig archive only.

Subset calculations from [Czech Academy of Sciences, Institute of Animal Physiology and Genetics, 2025](https://doi.org/10.5281/zenodo.15130305), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Associated article](https://doi.org/10.1167/iovs.66.1.48).
