# One unverified link can remove the contradiction

**Check the original week-10 a-wave maximum and its eye-specific baseline first.** In the first display of [Shayan et al., Figure 4B](https://doi.org/10.1016/j.exer.2026.111312), the [fixed-ratio contradiction](Contrast.md) needs this marker connected to the week-8 roster. It survives every permutation of ten common eyes, but can disappear if just one eye is outside that roster.

This post hoc calculation keeps C = 300 µV, U = 20 µV, the magnitude convention and either initial amplitude order. With t = A₀/(A₀+B₀) fixed over visits, the changes are x = tz+u and y = (1−t)z+u. Each eye and visit may have its own z = (g−1)(A₀+B₀) with |z| ≤ C and |u| ≤ U. The common-eye model also needs the same reference and compatible wave measurements across dates.

## What remains if one record is unreliable?

Both [readings](../shayan/Methods.md) admit the same example assignment, recomputing the fitted values separately. **Zero pixel movement** suffices for these alternatives.

* **One whole trajectory removed.** Nine of ten slots can fit at all three visits, retaining 27 paired observations. The full set cannot. No failure involving a second eye is forced after this particular removal.
* **One cross-week link unavailable.** Keep the other two visits for that slot. Now the construction links 29 pairs (58 plotted centers). Both centers of the remaining week-10 pair fit together with a separate ratio. All 60 centers are used. This relaxation allows a different underlying eye or reference. A missing name alone does not justify it if roster continuity is known.
* **Only the maximum x untrusted.** Keep 59 centers with the same ten linked trajectories, including that pair’s y. A compatible x can be just below 20 µV. This is a hypothetical completion. No actual replacement is inferred.

## How sensitive is full linkage?

Extra allowances apply to the plotted **changes** in µV. Each column varies one assumption at a time. With all ten slots linked, the model fits exactly on the indicated side of each threshold. Decimal values are approximate.

| Pixel allowance | Additional ±e on every marker | Additional ±d on only the maximum week-10 x |
|---|---:|---:|
| ±2 | e ≥ 4006498682840/521895308163 (7.677) | d > 31360/2447 (12.816) |
| ±4 | e ≥ 5545706081880/8889199919891 (0.624) | d ≥ 2079639780705/653578594669 (3.182) |

With no extra voltage allowance the switch lies strictly between **4.17783368 and 4.17783369 pixels**. Equality at the true switch permits a fit. The digits document arithmetic. Neither reading calibrates real measurement error.

## Why the thresholds are sharp

Using m, n, M, N from the [two-week proof](Contrast.md), define D = (m+U)(N−U) − (M−U)(n+U). While m ≥ U and the stated marker inequalities hold, positive D excludes a fit even with independent axis errors. Adding e reduces D by (m+n+M+N)e. Adding only d reduces D by (N−U)d. At ±2 the condition m−d ≥ U stops applying before D vanishes. Equality m−d = U still excludes a fit.

Immediately beyond that boundary choose x = U−ε and retain y at its center. Then u = U and t = ε/(U−y+ε) work at week 10. The other two visits of this slot fit every 0 < t ≤ 1/100, since z = (y−x)/(1−2t) and u = x−tz stay within bounds at both ends and vary monotonically. All other markers can stay at their nominal amplitudes.

At the other three boundaries D vanishes. Use the extreme pairs (−M,−N) and (m,n) after widening, with u = −U at both visits. The ratios coincide. Both ticks of each a axis move up by the allowed pixels and those of each b axis move down at weeks 8 and 10. Week 12 retains fixed ticks. Individual marker movements and any stated extra allowances remain available. The [finite baseline check](Ratios.md) shows why a fit near the strict ±2 cutoff can demand arbitrarily large b-to-a amplitude ratios. As the pixel radius increases through 4.17–4.18, D decreases strictly through zero. The other nine slots already fit at 4.17 with these translations. Their intervals only expand. The critical week-12 pair admits x = y = 2 at every t.

Run `python -B -S loss.py` here. [The checker](loss.py) tests the permutations and each fit using [exact gain and offset reconstruction](verify.py). The examples do not enforce mouse summaries, SEMs or unreported eye keys. No biological conclusion follows.
