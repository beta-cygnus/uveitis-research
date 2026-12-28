# How large a shared offset would a gain model need?

**The sign of the baseline b-wave peak relative to the trace baseline changes the answer.** In Vit D-15 at week 12, allow four source pixels of chart error. If every baseline peak was above the trace baseline, at least **three eyes need an offset exceeding 10 µV in absolute value**, two exceed 32.82 µV and one exceeds 35.24 µV. This holds under either a-wave polarity. With the baseline ordering unrestricted, the magnitude convention allows zero offset in every eye at this visit.

This exploratory extension uses [Shayan et al., Figure 4B](https://doi.org/10.1016/j.exer.2026.111312) and the [dark-wave readings and assumptions](../shayan/Methods.md). Check the original absolute waves, eye-specific week-0 reference, polarity, shared trough, trace weights and recording quality before applying this result. There is no empirical limit on the offset here. The numbers constrain one measurement model and do not identify a physical cause, functional injury or a particular eye.

## Model

Let positive A₀ and B₀ denote the initial magnitudes from trace baseline to trough and from trough to peak. Consider changes in those magnitudes

`x = (g−1)A₀ + u` and `y = (g−1)B₀ + u`.

Each eye may have its own positive gain g and signed common additive term u in µV. A positive u would correspond to a deeper trough after scaling if the trough alone supplied this term. **B₀>A₀** means the initial peak was above the trace baseline. This is unverified. Baselines have no upper bound. Each visit is analyzed separately with ten common eyes and arbitrary correspondence between the two wave plots.

## What survives unknown matching?

Each cell gives the **minimum number of eyes needing nonzero u / infimum of the largest |u| in µV** under the magnitude convention. The entries take conservative minima across two coordinate readings of the same chart. Positive infima are strict and rounded down. Zero is attainable. These are chart compatibility results, without constraints from summary bars or tests.

| Display | Week | ±2 px, unrestricted | ±2 px, B₀>A₀ | ±4 px, unrestricted | ±4 px, B₀>A₀ |
|---|---:|---:|---:|---:|---:|
| Reg-2.3 | 8 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Reg-2.3 | 10 | 1 / 4.71 | 2 / 32.81 | 0 / 0 | 1 / 28.72 |
| Reg-2.3 | 12 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Vit D-15 | 8 | 1 / 1.40 | 2 / 19.58 | 0 / 0 | 1 / 16.28 |
| Vit D-15 | 10 | 2 / 14.61 | 2 / 36.65 | 2 / 4.98 | 2 / 32.57 |
| Vit D-15 | 12 | 2 / 0.36 | 3 / 38.46 | 0 / 0 | 3 / 35.24 |

**Polarity check.** If the plotted a-wave is signed trough minus baseline, negate its change to obtain x. The Vit D-15 week-12 ordered result at ±4 px becomes 4 / 92.50, but week 10 allows 0 / 0. Even without baseline ordering, if one polarity convention applies throughout that display, either week 10 (magnitude) or week 12 (signed) requires at least two offsets above 4.47 µV in absolute value and one above 4.98 µV. This does not establish persistence in the same eyes. [All 96 cases](floors.csv) include both polarities.

## Why the week-12 bound holds

At ±4 px, four magnitude changes x are at most −2185/62 µV. Only three b-wave changes y can be that low. Thus at least one of those four has y>x. With B₀>A₀ this forces g>1 and **u<x**, even though both changes could be negative. The corresponding shortages at −2035/62 and −10 µV are at least two and three. For reversed polarity, positive x values need still larger y to avoid a positive offset. The code checks all three bounds under both signs. One exception to the baseline ordering can remove at most one forced eye at each cutoff, leaving two above 10 and one above 32.82 µV.

For a constructive example, use the disk reading with all x at their high endpoints and y at their low endpoints. This uses common tick shifts within each axis. Match ascending x ranks to ascending y ranks in order **1 2 3 6 7 4 5 8 9 10**. Set u=x−ε for ranks 4, 5 and 8 and zero otherwise. Any sufficiently small positive ε approaches the 2185/62 limit. The replay substitutes ε=0.01 and A₀=200 µV and verifies both equations. B₀ may be extremely large. This is a mathematical witness only.

## Exact replay

Run `python -B -S floors.py` in this folder with Python 3.10+. The solver first allows independent tick shifts per dot to get an outer bound. A pair can fit if x−u and y−u have the same strict sign or both vanish. With B₀>A₀ the second must also have larger magnitude unless both vanish. Choosing |g−1| sufficiently small then makes all starting and later magnitudes positive.

The script finds the minimum number of nonzero offsets by matching, then searches the finite set of pairwise limits for the smallest possible maximum. A separate check counts shortages of compatible partners over every subset of a-wave dots at zero and at the exact limit. Finally, a single assignment per case meets both bounds with common tick shifts. The CSV gives the shifts in units of the allowed amplitude translation (dx, dy), the b ranks in ascending x order, and strict=1 where the exact fraction is excluded. These assignments are possible examples only. Different rows need not be simultaneously attainable with shared baselines across visits or a single calibration across displays.
