# Two ways a fixed baseline can rule out a fit

**A separate fit at each visit can require incompatible starting values.** These two post hoc checks use the **reversed** a-wave convention in [Shayan et al., Figure 4B](https://doi.org/10.1016/j.exer.2026.111312). The [primary reading](../shayan/README.md) uses a positive a-wave magnitude. Neither rejection below applies automatically to that reading.

Use the [calibration assumptions](PLAN.md) with ten common eyes. Let x be the negative of the printed a-wave change and y the printed b-wave change. Subtract the same signed offset u from each. If gain differs from one, their ratio is

`(x−u)/(y−u) = A₀/B₀`.

Both corrected changes must have the same sign. If gain is one, x=y=u and any positive baseline ratio is possible. An eye's starting ratio is fixed, so the **number of eyes** above any threshold must be the same at every visit. Gain and offset can vary freely by eye and date subject only to |u|≤U. We remove the cap C entirely.

| Display and chart allowance | U (µV) | Baseline condition | Week 8 | Later visit |
|---|---:|---|---:|---|
| Reg-2.3, ±4 px | 50 | A₀>B₀ | 0–1 | 3–6 at week 10 |
| Vit D-15, ±2 px | 20 | A₀>1.2 B₀ | 0–4 | 5–7 at week 12 |

The entries are separate minimum and maximum counts over all pairings and independent marker boxes, in both coordinate readings. In the solver's notation t=A₀/(A₀+B₀), the two tests use t>1/2 and t>6/11.

## Check by hand

* **Reg-2.3.** At week 8 nine y are below −50 and all x exceed −15. Those nine ratios must be below one. At week 10 three x exceed 66 and every y is below 10. Those three ratios must exceed one. At most one versus at least three is impossible.
* **Vit D-15.** At week 8 all x lie between −81 and 78. Three y above 73 require ratios below 58/53. Three y below −102 require ratios below one. At most four ratios can exceed 1.2. At week 12 seven x exceed 21, while only two y can reach 14. At least five pairs must have ratios above (21+20)/(14+20), which exceeds 1.2.

**Sensitivity.** Reg still fails at U=52.68 µV, where eight y below −52.68 permit at most two ratios above one at week 8. Vit still fails at U=21.53 µV, with seven x above 21.53 at week 12. These additional checks do not locate an exact crossover. Failure also holds for smaller allowances and tighter gain caps by inclusion.

Run `python -B -S bands.py`. It checks the inequalities on the [marker readings](../shayan/Methods.md), then separately enumerates feasible counts with a subset recursion. For positive corrected magnitudes, the smallest possible ratio is tested at u=−U. For a ratio above r≥1, maximize x−r y+(r−1)u while preserving positive corrected changes. Negating x, y and u covers negative changes. Neither approach infers identities, the actual baseline ratio or a biological effect.
