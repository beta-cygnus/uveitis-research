# Display resolution and reproducibility

Run `python -B -S mobility.py` in this folder in the full project. Add `--raw PATH_TO_ERG` with the ERG directory extracted from [the original deposit](https://doi.org/10.5281/zenodo.15130305) to verify both PDF digests, printed data, crosses, support summaries and time-dependent constructions. Python 3.10+ standard library. Use `--pig PATH_TO_NEXT_PIG` for an alternate location of the [study folder](../../pig/README.md).

[limits.csv](limits.csv) gives the largest archived-minus-alternative step-6 distance per visit in vertical quanta. Multiply each by C = 3500/1141 µV. For vertex radii include all vertices within that many positions of the stored mark. For ms radii compare horizontal distances on the displayed plot. Neither convention establishes the underlying acquisition rate. Without the original PDFs, the script checks the algebra on supplied summaries and amplitudes. Source mode also recomputes the geometry.

## Why rounding does not settle this example in favor of unchanged input

The following are **assumptions**, not documented tolerances. Assume the same sample gives the marker and numeric distance, one common monotone display quantizer per axis, each plotted coordinate within half a display quantum, and each printed amplitude within 0.005 µV. Treat the vertical scale and horizontal time span as fixed first. No undisplayed curve is inferred.

Let e be the true minus plotted downward coordinate of the archived a mark. For either distance z with plotted separation d, e minus the corresponding N or b error is z/C − d, up to ±0.005/C. Intersect the two resulting e intervals with [−½,½]. The printed pairs at step 6 are (90.81,153.29) and (98.80,215.44) µV. The displayed separations are (29,50) and (33,71) quanta. Thus e₀ ≥ 0.10243 and e₁ ≤ −0.28957. An alternative vertex has error between −½ and ½. In quanta the worst extra contribution to δ₁ − Gδ₀ is at most

```
(−0.28957 + ½) + 1.10 (½ − 0.10243) = 0.647757.
```

Relative horizontal error is at most one quantum. A true local minimum among sampled values must remain a weak local minimum under common monotone rounding. Even widening the ±4 ms window by the horizontal error, the largest displayed reduction at those vertices is 2 quanta later and zero earlier. Hence u₆ ≤ (2 + 0.647757) C = 8.122 µV rounded, below the relaxed requirement of 215.435/1.10 − 1.10 × 153.295/0.90 = 8.489… µV. With independent ±1 ms displacements, the enlarged later envelope reaches only 1.925 quanta, giving 7.892 µV. The calculations allow marker displacements measured on the same amplitude scale as the offset. A separate gain or filter changing those displacements would require a different analysis.

For a common signed delay on both dates, the nominal displacement on each side of the step-6 trough increases weakly with absolute lag. At any lag, use one extra horizontal quantum later and one less earlier, stopping at zero. Maximize the resulting linear differences at all shifted vertex times and endpoints. This yields at most one quantum before vertical slack, or 5.055 µV with it. Widening the full spans of 1,141 vertical and 2,140 horizontal quanta by ±1 independently still keeps all three primary exclusion bounds below 8.304 µV. The nominal 1.302 ms boundary in [the main check](README.md) is a property of the displayed polylines, without this extra rounding allowance.
