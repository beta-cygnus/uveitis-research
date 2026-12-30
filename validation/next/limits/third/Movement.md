# How close to fixed would the gains have to be?

At G ≤ 1.15 and a 20 µV net offset limit, **at least one mouse would need an absolute change in reciprocal gain h = 1/g of at least 0.00928** from week 8 to week 12 at a two-pixel allowance. At three pixels that lower bound falls to **0.00104**. These are dimensionless differences in h. Neither is a measured drift, a percentage change in the instrument setting or a sufficient allowance for a fit.

Both bounds cover all 6,070,680 disjoint five-mouse assignments within the four +0.3 control panels, both chart readings and all dot pairings in the [history model](README.md). Each mouse shares one gain across both eyes and waves at a visit. A recording history could exclude the explanation if an independent upper limit for **every** mouse lay below the relevant bound. A stable device setting alone provides no such limit.

| Starting panel | 2 px, reading 1 | 2 px, reading 2 | 3 px, reading 1 | 3 px, reading 2 |
|---|---:|---:|---:|---:|
| DMDnull | 0.04050 | 0.04155 | 0.02986 | 0.03092 |
| Mdx2cv | 0.02349 | 0.02459 | 0.01260 | 0.01368 |
| Mdx5cv | 0.04023 | 0.04121 | 0.03045 | 0.03143 |
| Mdx | 0.00928 | 0.01013 | 0.00104 | 0.00188 |

All entries are rounded down. The two readings use the same chart. The three-pixel comparison is exploratory.

## Derivation

Use the [fixed-gain residual](history.py) B with λ = 1.45 for Mdx and 2 elsewhere. Its lower bound applies to the week-8 gains even when week-12 gains differ. The week-12 correction gives

`B ≤ max |h₈ − h₁₂| × Σ |s A₁₂ − 20|`.

Here Σ adds the two within-group mouse averages. For each group, combine the smallest starting magnitude with the two lowest possible week-12 changes. Even at three pixels this gives more than 20 µV in R and more than 15 µV in V. Thus the absolute terms are A₁₂ − 20 in R and A₁₂ + 20 in V. The constants cancel. Bound the remaining sum above by the ten largest starting magnitudes in that panel divided by five plus the two largest chart mean changes. The latter move both ticks down and all dots up by the allowed pixels. Reverse those directions for the lower check. Each point stays between the ticks.

Divide the exact lower bound on B by that upper bound for the same panel and reading. Run `python -B -S movement.py` for [all 16 cases](movement.py). This uses the same [Liber control summaries and licence](../scales/README.md) as the history calculation.
