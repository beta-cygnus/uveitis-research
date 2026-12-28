# Can the ERG error bars narrow persistent bilateral changes?

**Conditionally, yes.** In [Shayan et al., Figure 4B and Statistical Analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/#F4), the second dark-adapted b-wave bar admits zero to two mice with both eyes below their own week-0 amplitudes at **all three displayed late visits** from the nominal dot signs alone. Requiring the reported five-mouse SEM narrows this to **zero or one**. Zero remains possible. No scan is linked to an eye or mouse here. “Persistent” covers weeks 8, 10 and 12 only, regardless of changes between them.

### Why the upper limit changes

At week 10, four of the ten changes in that bar are below zero. Packing them into two mice forces all six other dots to pair among themselves. Even the least variable such arrangement requires an SEM of **20.12 pixels** for the five pair averages. The plotted caps are about **16 pixels** from their midpoint. With each dot and cap allowed to move two pixels, and the zero line one, the signs remain fixed for this bar and the gap cannot close. The best-case SEM remains at least 19.12 pixels, above a maximum displayed half-span of 18. The same restriction at week 8 is more sensitive to the zero line.

The analogous upper limit for the second dark-adapted a-wave bar drops from three to two. **No positive lower bound is gained** across the six series. Apparent tightening from 2–4 to 2–3 in the first dark-adapted b-wave bar disappears at two-pixel cap tolerance. See [persistence.csv](persistence.csv). The columns A and B refer to first and second bar positions in each chart. Each series is analyzed alone. These are mathematical bounds on signs, without a minimum magnitude criterion or any inference about the cause.

### Assumptions that matter

The [author manuscript](https://doi.org/10.1016/j.exer.2026.111312) describes a single cohort with five mice per group, both eyes assessed, and summaries on the five mouse averages. Figures 2 and 3 use the same display convention but give no cross-modal identities. Figure 4B gives changes from baseline. This analysis assumes the same ten eyes throughout, one separable marker per eye, bars centered on the mean change and ordinary symmetric SEM from the five paired averages. No temporal or cross-modal linkage is inferred from horizontal jitter or vertical ranks.

All 18 clusters admit multiple matchings under this interpretation, **48–280 of 945** at nominal dot centers with both caps within one pixel. A descriptive SEM computed on the ten dots would also fit all 18 within that tolerance. Consequently the chart alone cannot identify the variance calculation. If the error bars encode another summary, **discard the SEM restriction**. The signs still warrant checking with original eye identifiers. The counts of matchings carry no probability interpretation.

### Calculation and verification

[centres.csv](centres.csv) records approximate zero, cap and dot-center rows in a 1600 × 1708 WebP of the public figure, indexed from zero at the top. Increasing row means decreasing amplitude change. The ten dots are sorted solely for enumeration. Cap ends were read from the thin horizontal strokes, avoiding the thick bar edges. Calculate in panel pixels since the axes are linear and have different scales. No original amplitude precision is claimed.

For each matching let m contain its five pair averages. The SEM is the Euclidean norm of centered m divided by √20. Compare mean ± SEM with the two caps. For a dot tolerance e, each pair average moves at most e, so centering cannot increase the perturbation norm beyond √5 e. The SEM can therefore move by at most e/2 and the mean by e. [panels.csv](panels.csv) gives residuals and bounds. **Nominal1/2** fix dots and allow one/two pixels per cap. **Outer1/2** also allow one pixel each for dots and zero. **Wide** allows two pixels for dots and caps and one for zero. The latter three screens are conservative necessary conditions, with approximate reading tolerances chosen for sensitivity. Uncertain signs are allowed either way.

For weekly bilateral counts k₁,k₂,k₃ among five mice, the minimum three-way overlap is max(0, k₁+k₂+k₃−10) and the maximum is the smallest k. Unknown mouse labels can achieve those extremes. The wide outer limits equal the attainable nominal two-pixel limits for all six series. This equality applies here to the three-visit endpoints, not every per-week pairing.

Run `python -B errors.py` and `python -B test_errors.py` here with Python 3.10+ and the standard library. Only `--write` regenerates the two result tables. Optional `python -B errors.py --image ORIGINAL.webp` requires Pillow. It checks the source hash and separate dark centers at the transcribed heights, using a radius of 4.7 pixels and at least 56 dark pixels per marker. It does not validate the manually read error caps. No images or original animal records are included.
