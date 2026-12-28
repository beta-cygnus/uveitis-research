# Could a change in the common trough account for both amplitudes?

**At a 10% allowance, one gain alone fits six of eleven right eyes. A separate shift of the shared trough at each strength admits four more.** One of those four needs a shift exceeding 57 µV. One eye still fails at 20% even with unbounded shifts. No independent limit on marker error or gain is available here. Retain the actual marked trace and gain information before attributing either a fit or a failure to ocular change.

This is a [planned exploratory check](PLAN.md) of existing minipig recordings outside uveitis. Use the same right eye at baseline and follow-up, dark-adapted step labels 3–6. The [source audit](../../pig/Source.md) gives the limits of those labels and published comparisons. We assume matched effective input for this calculation. We cannot establish it from the reports.

| Allowance per reading | One gain, no shift | One gain, shifts | Gain per step, no shift | Gain per step, shifts |
|---|---:|---:|---:|---:|
| 0% | 0 | 0 | 0 | 11 |
| 5% | 0 | 5 | 2 | 11 |
| 10% | 6 | 10 | 9 | 11 |
| 20% | 9 | 10 | 10 | 11 |

Counts are out of the same 11 animals. Each gain applies to both waves in an eye. Tolerances are hypothetical independent bounds on each reported magnitude at **both** visits, without a probability model. The last column illustrates a loss of discrimination. At zero allowance every printed B−A is positive, so a separate ratio of later to earlier B−A by step always supplies a gain and then a shift.

[What must vary besides the trough?](Interpretation.md) A shared shift alone preserves B−A. All eleven eyes fail the one-gain test without some separate variation in the two distances. The 10% example permits that extra freedom.

[Removing one strength at a time](Steps.md) tests whether the B435 exclusion depends on a single pair of readings. Use the [local calculator](../records/README.md) with a separately verified file.

## Two useful checks

* **B435 fails at 20%.** Even after freely shifting both magnitudes together, step 3 requires g ≥ 8259/1762 (about 4.687), while step 5 requires g ≤ 51831/18745 (about 2.765). A timing concern in step 1 falls outside the four labels used. Allowing step-specific gains alone fits this eye at 20%. This failure concerns a single model of recording change.
* **B426 fits at 10% only with a substantial offset requirement.** Step 4 caps g at 126155/134884. At that gain, step 5 requires at least 101.77/1.1 − g × 33.69/0.9 = 57.507 µV added to both fitted magnitudes (rounded). That maximum suffices across steps. B438, B439 and B449 require maxima of 5.39, 5.64 and 3.98 µV respectively. The data do not tell us which magnitudes are plausible errors.

## What changes with the reference?

Using upward ordinates, write A = N−T and B = P−T where T is the a trough, N the reference marker and P the b peak. The [geometry audit](../../pig/audit/README.md) supports these signs on the retained reports. Of 12 paired right eyes, B422 had a above N at baseline and is excluded. This selection does not establish trace quality.

For fitted positive distances, A₁ = g A₀ + u and B₁ = g B₀ + u. A lower trough relative to both other landmarks adds a positive u. This is a net change in µV on the later scale. Moving the entire trace by a constant cancels in each distance. Moving only N changes A alone. The shared shift cancels in B−A = P−N. There is no response-shape constraint or horizontal shift here, unlike the [earlier reference comparison](../../pig/reference/README.md).

Keep printed B. Replace A throughout with the displayed N-to-a distance, first-visible-vertex-to-a distance, or printed A plus the downward N offset from that vertex. At 10% each alternative retains the same ten shifted fits. The first-vertex distance reduces B426's minimum to 41.11 µV. Without shifts the displayed N convention still admits six eyes, but the direct first vertex and offset variants admit five each, losing B434 and B428 respectively. Those new minima are only about 0.57 and 0.01 µV. No alternative establishes a better baseline.

## Exact calculation

A printed value x bounds the fitted value by [x/(1+e), x/(1−e)]. Denote the earlier and later bounds by X⁻, X⁺ and Y⁻, Y⁺. At any positive g a wave allows every signed u in [Y⁻−gX⁺, Y⁺−gX⁻]. Within each step require both lower endpoints to be no larger than either upper endpoint. These linear inequalities across all steps give an interval [L,H] restricted to g > 0, or an empty set.

To limit every |u| to M, each wave further requires (Y⁻−M)/X⁺ ≤ g ≤ (Y⁺+M)/X⁻. Pair all lower and upper bounds including L and H. The least M is the maximum of zero and the following quantities over wave-step records i and j.

* L X⁻ⱼ − Y⁺ⱼ
* Y⁻ᵢ − H X⁺ᵢ when H is finite
* (Y⁻ᵢ X⁻ⱼ − Y⁺ⱼ X⁺ᵢ) / (X⁺ᵢ + X⁻ⱼ)

These comparisons suffice because intervals on a line share a point whenever the largest lower bound meets the smallest upper bound. A positive gain can be attained since each additional upper bound is positive. The same argument gives the gain interval at the minimum.

## Offline verification

Run `python -B -S observed.py` then `python -B -S test_observed.py` here. Only `--write` on the first command regenerates [results.csv](results.csv). Both accept `--pig PATH` to the [input directory](../../pig/). The tests independently bound g from B−A, search the piecewise-linear offset envelope at its breakpoints and construct feasible fitted distances. The table records exact fractions. A zero lower gain bound is open, `inf` is unbounded, blank numerical fields mean infeasible. `g_min,g_max` allow any shifts, `g_at_min_lo,g_at_min_hi` attain `min_u_uv`. The per-step minimum is the largest of the four individual minima.

Derived calculations from the Czech Academy of Sciences, Institute of Animal Physiology and Genetics, [Full-field electroretinography data](https://doi.org/10.5281/zenodo.15130305), 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [Kiraly et al., IOVS 66(1), 48](https://doi.org/10.1167/iovs.66.1.48). Changes comprise selecting paired steps, varying the reference and computing compatibility bounds. No original waveforms included.
