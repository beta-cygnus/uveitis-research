# Why three successful visit fits can fail together

**With C = 300 µV and U = 20 µV, all three weeks fit separately at the plotted centers. No fixed set of eye ratios fits weeks 8 and 10 together, even allowing ±4 pixels and arbitrarily large C.** This post hoc check uses the first display (Reg-2.3) of [Shayan et al., Figure 4B](https://doi.org/10.1016/j.exer.2026.111312). It requires ten shared eyes, one marker per eye in each panel, matching eye-specific week-0 references and positive a-wave magnitude convention. Both [coordinate readings](../shayan/Methods.md) are readings of the same chart.

For each eye let A₀ and B₀ be positive starting amplitudes, t = A₀/(A₀+B₀) fixed across visits, in either order. At each visit allow a positive gain g and a shared offset u to vary independently by eye. Write z = (g−1)(A₀+B₀). The limits are |z| ≤ C and |u| ≤ U, both in µV. The modeled changes are x = tz+u and y = (1−t)z+u.

## Control with the fixed ratio requirement removed

At each week separately pair the ten x centers in sorted order with sorted y centers. Use u = −U when (x+U)(y+U) > 0 and +U otherwise. Then z = x+y−2u and t = (x−u)/z. For these data every t is strictly between zero and one. Upper limits for the largest |z| at weeks 8, 10 and 12, rounded up across both readings, are 241, 263 and 286 µV at U = 20, or 231, 253 and 276 µV at U = 25. Taking A₀+B₀ = C+(U+1)/min(t,1−t) makes g = 1+z/(A₀+B₀) and both later amplitudes positive. This constructs possible values without estimating any actual baselines.

## One eye must satisfy both constraints

Use independent intervals about each marker as in the [plan](PLAN.md). At week 10 the highest x marker has lower endpoint m and every y is at most n. At week 8 every x is at least −M and negative y values are at most −N. Both readings give M > N > m > n > 0. Every positive week-8 y exceeds both m and every week-8 x. No week-8 y interval includes zero.

* For 0 ≤ U ≤ m, the week-10 marker requires z > 0. Even when x = U, z = 0 would force x = y. Its odds t/(1−t) = (x−u)/(y−u) are at least (m+U)/(n+U), minimized at u = −U.
* At week 8 a positive y forces z > 0 and t < ½. A negative y forces z < 0. Then the odds are (u−x)/(u−y) ≤ (M+u)/(N+u) ≤ (M−U)/(N−U). This upper bound exceeds one and covers both signs.

The bounds conflict for **every C** when U ≤ m and U < (mN−Mn)/(m+M−N−n). The exact exclusion from these inequalities is U ≤ 80300/2447 at ±2 pixels and U < 136836656596700/6009976917553 at ±4 pixels, approximately 32.81569 and 22.76825 µV. Use the fractions for ties.

| Pixel allowance | U (µV) | Week 10 requires t at least | Week 8 permits t at most |
|---|---:|---:|---:|
| ±2 | 20 | 0.724132 | 0.525841 |
| ±2 | 25 | 0.697107 | 0.529405 |
| ±4 | 20 | 0.620628 | 0.604606 |
| ±4 | 25 | 0.607000 | 0.620165 |

Displayed limits round outward. At the ±4 crossing, the pairs (−M,−N) and (m,n) with u = −U at both dates attain equality for this eye with C = 85. At ±2, for U > m choose e = min(1,U−m), d = m−n. Taking (m,n) at week 10 with u = m+e gives t = e/(d+2e). At week 8 take (0,P), where P is the lower endpoint of the positive y interval, and u = −eP/d. The same t works with C = 40.

These boundary examples concern **one eye at two visits**. They establish no complete fit for the remaining eyes, the third visit or a tighter C. Rejection is conditional on the stated links, conventions and limits. It cannot identify a biological cause. Run `python -B -S contrast.py` here to check the controls, inequalities and endpoints with exact fractions.
