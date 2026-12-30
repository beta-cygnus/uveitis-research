# Can one change in electrode position simply scale both waves?

**A conditional check with human data.** [Brouwer et al., Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7205847/#Tab2) compare two DTL electrode positions in a light-adapted exam of 200 people with noninfectious uveitis, including affected and unaffected eyes. [The methods](https://doi.org/10.1007/s10633-019-09733-3) give a fixed order, lower lid first and fornix second. At 3.0 cd·s/m² let a and b denote an eye's amplitude ratios between these positions, both lower lid divided by fornix. Both ratios are dimensionless.

For a single common change in gain within an eye, stable waves and no additional error, a/b would be 1. The table's separate percentiles challenge this simple explanation **if the same eyes contribute to both distributions, ratios are positive and the same monotone, scale-equivariant empirical quantile rule is used.** We did not verify the per-wave eye keys, missingness or quantile implementation. Keep this as a conditional test.

| Percentile | a | b | Necessary exception allowing for two-decimal rounding |
|---|---:|---:|---|
| 2.5th | 0.55 | 0.78 | Some a/b ≤ 0.555 / 0.775 ≈ 0.716 |
| 97.5th | 2.34 | 1.75 | Some a/b ≥ 2.335 / 1.755 ≈ 1.330 |

No eye need have exactly the ratio of the two quantiles. However, if every eye has a/b between l and h, multiplying each eye's b ratio by l and h bounds that eye's a ratio. Taking the same quantile preserves those bounds. Thus at least **two distinct eyes** would depart from common scaling under these assumptions, one in each direction. No identity or frequency can be recovered.

As a sensitivity calculation, suppose each of the four amplitudes within a comparison is subject to a relative deviation of at most e from an otherwise stable two-wave model with a common position multiplier per eye. Then b/a is at most ((1+e)/(1−e))². Even allowing opposite errors in all four readings, the first row would require e ≥ (√(0.775/0.555)−1)/(√(0.775/0.555)+1) ≈ 8.33%. This lower requirement is neither an estimate of deviation nor an upper bound for another study. A shifted shared trough, filtering, noise or recording order could also affect the ratios.

These are human light-adapted measurements with DTL electrodes. They cannot calibrate [Shayan's dark-adapted mouse results](../Contrast.md), establish the effect of position alone, or close an [external validation question](../../../PLAN.md). [Public XML, Table 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC7205847.1/PMC7205847.1.xml).
