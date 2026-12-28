# How much recording variation would erase the group difference?

**Find the original absolute starting amplitudes and the acquisition schedule.** At a 1.10 reciprocal gain ceiling and no other error, a common change in mean peak can reproduce the difference at week 8 if both groups start at about **456 µV** or above. At week 12 the threshold is about **379 µV**. These are hypothetical equal starting levels. They are neither measured Shayan baselines nor estimated instrument errors.

## One endpoint at a time

Let R and V be the first and second series. X is the measured group mean at week 0. The measured change is r or v. Allow the follow-up to be scaled by a gain g relative to that starting measurement, from 1/G to G. Allow a net additive term up to U µV in either direction on the measured follow-up scale. If the error-free final means are nonnegative, the smallest corrected difference in changes is

```
(XV + v − U) / G − XV − G (XR + r + U) + XR .
```

This lets the errors go in opposite directions in the two groups. A value ≤0 permits a zero difference because the unadjusted difference is positive and the changes vary continuously. We are asking whether **the true mean changes could be equal**, including a shared nonzero change. A zero difference does not imply both eyes or groups stayed unchanged.

| G | b-wave week 8 | b-wave week 12 | Peak week 8 | Peak week 12 |
|---:|---:|---:|---:|---:|
| 1.05 | 1,154 | 794 | 863 | 720 |
| 1.10 | 615 | 435 | 456 | 379 |
| 1.15 | 436 | 316 | 321 | 265 |
| 1.20 | 346 | 257 | 253 | 208 |

Numbers are equal-start erasure thresholds in µV, rounded. Use [printed b and both chart readings](Contrast.md), ±4 pixels, U=0. With G>1 and a common start X, the threshold is the smallest `(v − G²r)/(G²−1)` across the allowed **pairs**. If both starts are known to be below it, the difference persists in this model even if the starts differ. Without an upper bound on the starting levels, an arbitrarily small gain difference can suffice at sufficiently large scale. [Related and independent recordings](repeat/README.md) illustrate the scale problem.

* One shared gain across both groups has a much smaller effect. The corrected contrast is `[v−r − (g−1)(XV−XR) − 2U]/g` in the worst additive case. The criterion depends on the imbalance in starting levels. It cannot erase a positive contrast with identical starting levels and U=0.
* With G=1 the reported 108.0 and 71.8 µV b differences alone require opposing net errors of at least 54.0 and 35.9 µV for the nominal means. For the peak b−a a moving shared trough contributes zero. A nonzero U for the peak would require a different source such as the positive peak or pre-flash mark.
* If each **date** has an additive bound E, use E in place of U in the first formula **and subtract another 2E** for the reference errors. For a shared gain subtract 2E after division too. A fixed adverse week-0 error is compatible with both weeks. Never add E and U for the same uncertainty. At equal b starts of 300 µV and G=1.10, the signed margin per date is about 15.0 µV at week 8 but only 6.45 µV at week 12. This comparison addresses systematic error in the group mean, not variability of one reader.
* The [shared-trough subtraction](Contrast.md) assumes identical accepted recordings. Gain, changed illumination, filtering, selection and background activity can remain. Each column above is a **separate explanation**. A valid explanation for both waves together must use the same gain and shared trough in a waveform.

## Can the independent mouse controls support those scales?

We replaced the unknown starts with **hypothetical group means** formed from [independent control data](scales/README.md). The Shayan group changes remain fixed to the reported and chart ranges. No animals are identified across studies. The controls are single-session and at different strengths. For each panel of n mice take all ordered disjoint sets of five, giving choose(n,5) × choose(n−5,5). Use identical membership at weeks 8 and 12, allow recording conditions to change by week and require zero corrected contrast at both dates.

At +0.3 log cd·s/m², 60 eligible mice from four current panels yield **6,070,680 assignments**. Each row counts those admitting a two-date explanation. A single shared visit gain admits **zero** for either endpoint over this grid without additive errors.

| G | Separate gains, b | Separate gains, peak | Separate gains, peak at ±2 px |
|---:|---:|---:|---:|
| 1.05 | 0 | 0 | 0 |
| 1.10 | 3,345,785 | 0 | 0 |
| 1.15 | 6,070,680 | 1,457,384 | 917,101 |
| 1.20 | 6,070,680 | 5,855,526 | 5,439,018 |

**Panel choice dominates.** At G=1.15, 1,449,891 of the 1,457,384 two-date peak fits come from the Mdx wild-type panel. Only 7,493 of 4,052,664 assignments outside it fit. The selected control scales determine the counts. The assignments repeatedly use the same 60 mice. They are not independent experiments or probabilities for the Shayan cohort.

**An independent error can change the conclusion.** At G=1.10, allowing a distinct peak or baseline error of up to 4 µV per date permits 24,400 two-date peak fits. At 15 µV it permits every assignment with different group gains. A common gain still permits just 250 at 15 µV. Those stresses are symmetric group-wide allowances. The [individual stored waveforms](markers/README.md) demonstrate sensitivity to peak time but supply no such bound on a group’s systematic error.

## Check before transferring to a lab

For arm-level gains the formulas above assume nonnegative final means for the separate-gain extremes. With gains varying by eye, require nonnegative final amplitudes per eye after the allowed errors or use separate signed contributions. For example, with U=0 the signed per-eye minimum equals the positive-endpoint formula minus (G−1/G) times the **sum of the two groups’ mean absolute negative parts** of final amplitudes. Otherwise a small positive mean can conceal sign reversals. These simulations apply gain at group level. No probability model for individual errors is assumed.

[Derivation and test cases](bounds.py) · [Margins](bounds.csv) · [Group enumerator](alloc.py) · [All 1,200 panel cases](allocations.csv) · [300 summaries](summary.csv) · [Independent direct enumeration and example](alloccheck/README.md) · [Plan](Stress.md).

Run `python -B -S bounds.py` and `python -B -S alloc.py` here. All thresholds are rational. With unequal starts the test reduces to `(G−1)(XV+G XR) ≥ min(v−G²r) − (G²+1)U`. For date errors replace the U term by `(G+1)²E`. We check that a single chart reading attains both week limits. Common-gain thresholds use the unweighted minimum of v−r, which can occur at a different chart corner. The script counts disjoint sets using integer masks after sorting sums and checks the procedure against small explicit enumerations. The [independent check](alloccheck/check.py) uses every 10-mouse subset and all 252 ordered splits for the primary peak conditions.

Allocation tables and summaries adapt the [Liber et al. data](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include grouping, subtraction and sensitivity calculations.
