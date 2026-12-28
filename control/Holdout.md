# Does the side difference persist in separate animals?

**Yes for dark-adapted b-waves overall, with important calendar limits.** The right amplitude was smaller in 2,396 of 4,048 pairs (59.2%). The [reserved-sample plan](https://github.com/beta-cygnus/uveitis-research/blob/26d0a11087a9f7352af516c1ab6cf5d81559d676/control/Holdout-plan.md) was recorded after noticing a directional difference in the [initial comparison](README.md) and before retrieving these reserved measurements.

We removed all 726 case and candidate animals from 5,321 with a left light-adapted b-wave. Each remaining animal could contribute one ERG session. The 4,595 reserved animals are separate mice from the **same facility**. The holdout tests whether an unexpected pattern survives selection, with no independent validation of uveitis.

| Condition | Pairs | Right lower | Left lower | Equal | Median R/L | Median R − L | Mean right-lower rate across dates |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dark | 4,048 | 2,396 | 1,647 | 5 | 0.936 | −21.05 µV | 58.77% over 406 dates |
| Light | 4,578 | 2,215 | 2,362 | 1 | 1.012 | +0.47 µV | 50.30% over 417 dates |

* Across the same 4,035 mice with both measurements the respective right-lower counts are 2,389 and 1,950. In 830 the right eye was lower in the dark and higher in the light. The reverse occurred in 390. See [paired signs](signs.csv). The two amplitudes differ in scale. We compare sides **within** each condition.
* In the dark, 1,160 pairs meet R ≤ 0.8 × L while 608 meet L ≤ 0.8 × R. The corresponding light counts are 933 and 1,012. The threshold is a hypothetical reporting rule. There is no time interval in these comparisons.
* Dark-adapted right-lower fractions were 60.6% and 57.3% in the two halves of ordered recording dates, 59.7% in experimental mice and 55.5% among controls. Among dates with 10 or fewer complete pairs the fraction was 59.1%, versus 59.2% on larger dates. The size cutoff and the following family exclusion were diagnostic choices. After removing dates **and** litters shared with the original 726 animals, and unknown litters, 1,280 of 2,155 pairs (59.4%) retained that direction over 242 dates. These are descriptive sensitivity checks with overlapping subsets.
* The light result changes direction depending on weighting. Across all mice 48.4% had the right eye lower. Equal weighting of dates gives 50.3%. The [complete table](reserved.csv) reports median absolute differences, group sizes and date spans. The [per-date counts](dates.csv) allow alternative weighted summaries.

## Missing pairs and calendar changes

Even assigning all 547 missing dark pairs to the opposite direction leaves 2,396/4,595 (52.1%) right-lower in this frame. That bound does not apply to later years alone. In 2025 and 2026 the observed right-lower dark counts were 71/144 and 28/60, respectively. Later records often lack the other condition. The apparent trend among complete pairs need not extend to the unavailable observations. Forty dark pairs outside the frame lack a left photopic entry. Including these in a sensitivity gives 2,414/4,088 right lower. We keep the original denominator for the planned comparison.

A [separate chronological audit](../side-check/README.md) checks completeness and family coding, including the change in recent years. A [direct comparison with the published data](../order-check/README.md) recovers the original orientation of thousands of recordings and documents two date mismatches. Those records overlap the IMPC extract and cannot be counted again as an independent study.

## What could account for the pattern?

[Wotton et al., Methods and Figure S2](https://doi.org/10.1371/journal.pgen.1011886.s002) describe right before left for the dark condition and alternating eyes in the light condition in a JAX screen. The [paper](https://journals.plos.org/plosgenetics/article?id=10.1371/journal.pgen.1011886) describes quality review. Order and side could therefore be confounded. The recording order and trace acceptance of every IMPC entry cannot be reconstructed from that description. The result is consistent with several explanations, including measurement variation and selection. It does not establish an anatomical asymmetry, a causal order effect or a correction factor.

For a lab reanalysis, show a matched comparison by side and date before attributing a small response to inflammation, injury or clearer media. Compare equivalent sessions and preserve the original recording order if it is known. A pooled fraction from these mice cannot calibrate a Bristol experiment.
