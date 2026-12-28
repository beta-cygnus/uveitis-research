# Do the thickness bars identify the denominator?

**No.** The six thickness bars have 54 distinct dark marker locations. The caption of [Shayan et al., Figure 3B](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/figure/F3/) describes ten eyes per group and summaries based on five bilateral mouse averages. In every bar two numerical explanations fit within one pixel of both error-bar tips. One uses the visible locations alone. The other allows coincident locations among ten eyes and uses five pair averages. The plot cannot establish which dots belong together, whether any observations are missing, or how the authors performed their statistical analysis.

## Independent read

Bars `a` and `b` denote the first and second categories on the page at each week. They carry no anatomical side information. The raster supports approximately 15.79, 11.77 and 7.87 pixels per µm at weeks 8, 10 and 12. Reported changes below refer to baseline. Rounded graphical readings are descriptive.

| Bar | Locations | Cap midpoint ± half-span, µm | Visible mean ± SD/√count, µm | Compatible overplot patterns at 1 px |
|---|---:|---:|---:|---:|
| 8a | 9 | 5.93 ± 0.93 | 5.91 ± 0.93 | 2 |
| 8b | 9 | 6.09 ± 1.18 | 6.08 ± 1.18 | 1 |
| 10a | 9 | 4.64 ± 1.08 | 4.63 ± 1.10 | 2 |
| 10b | 10 | 6.29 ± 1.28 | 6.29 ± 1.28 | 1 |
| 12a | 8 | 2.66 ± 2.28 | 2.67 ± 2.28 | 6 |
| 12b | 9 | 6.02 ± 0.90 | 6.02 ± 0.88 | 4 |

The largest difference between an error-bar tip and the visible-dot calculation is 0.343 pixels after rounding up. SD/√count is a check on rendering. Correlated eyes preclude an independence claim from that calculation. The closeness warrants asking for actual eye counts by visit, bilateral pairing and the software's plotting table before using the figure for within-mouse comparisons.

## Why a matching picture is insufficient

[The caption](https://doi.org/10.1016/j.exer.2026.111312) motivates a conditional check. Suppose ten eye values map to the visible marker locations. Require at least one eye per location and allow repeated use only at those same coordinates. For each pattern evaluate all 945 partitions of ten slots into five pairs. For a given partition take the mean and sample SD/√5 of the five pair averages. Compare both reconstructed tips with the measured tips. This is a compatibility calculation on integer pixel centers, with no model for the software's horizontal jitter, rounding or clipping. It cannot prove that overplotting occurred.

[`witnesses.csv`](witnesses.csv) gives one **hypothetical numerical example** per compatible pattern at a one-pixel tolerance. IDs restart at each bar in [`dots.csv`](dots.csv). For example, the `8b` witness repeats location 5 once and uses location pairs 1+4, 2+5, 3+7, 6+8 and 9+5. The two occurrences of 5 stand for distinct hypothetical eye slots. The maximum tip discrepancy is 0.5243 pixels. No label in this table identifies an eye or links visits. Bar `10b` has one possible multiplicity pattern because all ten locations are already visible.

At least one witness per bar fits within 0.55 pixels even with a maximum of two slots at any location. At 0.5 pixels bar 8b loses its witness. [`checks.csv`](checks.csv) gives counts at 0.5, 1 and 2 pixels. Tolerances are rendering sensitivities, with no probability attached. If exact overplotting is relaxed, unlocated values are even less constrained. For example, in 12a assuming ten equally weighted eyes, a ±1 px midpoint and ±1 px per visible center bounds the **sum** of the remaining two y coordinates by 10 × 830.043 − 6640 ± 18 px. That sum leaves either coordinate unidentified.

## Source and replay

[`PLAN.md`](PLAN.md) records the reading approach after visual inspection. Pixel coordinates use a zero-based top-left origin. Disk centers minimize mean grayscale within radius 4.55 px locally, with a cutoff of 44 on 0–255. The retained disk means range from 4.46 to 17.32. The next candidate in any bar is at least 68.09. Radii 4.0 and 5.2 preserve the counts, with shifts of at most one pixel in either coordinate. The two locations near y = 851 and 853 in 12a lie on or close to the zero line. Signs near zero require particular caution. Tick centroids determine a linear scale. Upper and lower cap centroids use selected strips away from interfering dots, relative to white and gray backgrounds. Their midpoint avoids the thick top border of each bar. The stored decimal places enable replay, without implying subpixel biological precision.

Run `python -B replay.py` and `python -B test_thickqa.py` from this folder with Python 3.9+ and the standard library. The tests evaluate each saved witness directly from its five pair averages and check enumeration coverage. Optional `python -B source.py PATH_TO_WEBP` verifies the hash of the [original 1599 × 969 PMC raster](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/347eed709d79/nihms-2223742-f0003.webp), extracts locations and recalibrates axes and caps. Tested with NumPy 2.3.5 and Pillow 13.0.0. Different image decoders may give small differences. All readings are derived from the published display. The source figure remains at PMC.
