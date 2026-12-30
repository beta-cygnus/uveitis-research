# Can one recording change explain both waves?

**A separate gain fit for each endpoint can give the wrong answer for the waveform.** In a constructed week-12 example each of a, b and the peak above baseline can separately be reconciled with no systematic trough error. If both waves must use the same recording gain, the smallest required error is **40.58 µV per group**. The [independent calculation](jointcheck/README.md) reproduces this result. It uses a particular outside control split in place of missing baseline levels. It does not measure an error in the source study.

## What a lab would need to decide

Take the two dark-adapted waves from the same accepted trace at each visit. Check the sign and the contribution of each mouse. At a given gain ceiling, ask whether the corrected **mean change** in each wave could be the same in the two groups. The common change can differ between waves and dates. The calculation addresses a recording explanation for an observed difference in means. It is not a hypothesis test, a correction to the paper or evidence of a treatment effect.

We used [Shayan's printed b changes and chart a changes](Contrast.md). We kept each starting profile and the reference error fixed across weeks 8 and 12. Where gain differs by group it can also vary at each follow-up, but it must stay in [1/G, G] and act on both waves. Each starting profile below is hypothetical for Shayan. These results use **G = 1.15**, which permits gains down to 0.870. The [gain evidence](Gain.md) does not establish a cap for the actual study.

| Starting group means in µV, listed as (b−a, b) | Nominal first reading | ±4 pixels, first reading | ±4 pixels, second reading |
|---|---:|---:|---:|
| [Independent split](alloccheck/README.md), R (337,700) and V (302,630) | No fit at week 8 | 33.19 / 16.47 | No fit at week 8 |
| [Illustrated control scale](comparable/README.md), both (950,1414) | 18.85 / 8.96 | 13.94 / 6.61 | 14.25 / 6.76 |
| [Related chronic study scale](repeat/README.md), both (144,276) | No fit | No fit | No fit |
| Illustrative middle scale, both (300,600) | No fit | No fit | No fit |

Each pair gives two **alternative** minimum bounds in µV for both dates. The first is the net shift U after scaling each baseline. The second is the error E on each date, with the same week-0 errors used at both follow-ups. Do not add these budgets. A fit means at least one set of changes in the chart ranges works. No fit means the peak above baseline already fails, so even unlimited shared trough movement cannot rescue the model.

**The first split is borderline.** Its week-12 nominal requirement of 40.58 µV does not supply a joint fit at week 8. Allowing four pixels per dot and tick produces a two-date fit on just one reading. With two pixels neither reading fits both weeks. At G=1.20 and ±4 pixels both readings fit with a net allowance of 33.17 and 33.64 µV respectively. The [paired recordings](repeat/README.md) give a concrete reason to look at the actual mark positions before accepting such a large shift.

Across four starting profiles, six gain ceilings, two readings, three pixel allowances and two gain models, 79 of 288 cases admit a solution when trough bounds can grow. All use potentially different gains by group. **None of the 144 cases with one common visit gain fits.** These counts describe chosen examples, not frequencies in a population. Approximate values in the first row use full precision in the code.

## How the joint test works

Use positive a-wave magnitude, b measured from the same trough, and P = b − a. Write X for the starting mean of a wave, Y for its final mean, R and V for the two groups and h for reciprocal gain. For each wave the difference of corrected changes is zero exactly when

```
hV (YV − uV) − hR (YR − uR) = XV − XR .
```

The two waves share u within each group. Subtraction eliminates u. Put t = hV/(hV+hR) and z = 1/(hV+hR). For either wave let L = t YV − (1−t) YR − z (XV−XR). Both waves must yield the same value m of L. The least net allowance is |m|, attained by uV=m and uR=−m when the resulting wave magnitudes are nonnegative.

* The gain bounds form a polygon in (t,z). With chart uncertainty L for each wave spans an interval. A common axis is shared by both groups. Endpoint lines change only at a finite set of t values. Intersect the intervals and minimize the distance to zero over the resulting polygons. Interpolating between two feasible calibrated mean pairs is valid because the axis denominator is shared and positive. Rescaling the interpolation weights by their denominators gives a feasible point in the original coordinate box.
* For date-specific errors choose R and V reference errors +d and −d. Follow-up errors −f and +f must satisfy m = f + 2zd. The least single-interval bound is |m|/(1+2z). This linear-fractional objective has a vertex optimum on each sign region. For two dates, the larger individual minimum is a lower bound. At that bound [reference.py](reference.py) intersects all intervals for d at the two selected optima. Every feasible row passed with a shared reference. This is an explicit certificate for this grid, not a general interchange of two independent optima.
* Each constructed solution is verified with the two original wave equations and nonnegative corrected a and b. Chart extremes relax any additional restrictions from SEM caps or individual eye assignments. A feasible aggregate fit does not reconstruct individual traces. Signs of P and the distribution of recording effects still matter.

[Single-date outputs](joint.csv) · [Two-date results and common-reference certificates](reference.csv) · [Plan](JointPlan.md) · [Independent nominal check](jointcheck/README.md). Blank values indicate an excluded scenario. E and U may use different gains. The reference file lists the gains and error terms for the date-specific solution. Values are printed to finite precision. Calculations use exact fractions.

Run `python -B -S joint.py`, `python -B -S reference.py` and `python -B -S jointcheck/check_joint.py` here. The control-derived summaries adapt the [Liber et al. archive](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include regrouping and joint sensitivity tests.
