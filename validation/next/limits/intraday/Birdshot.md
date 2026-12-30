# An aggregate check in posterior uveitis

**At least one paired left eye required different a and b ratios under the published summary formula.** For the same-day dark 3.0 results, the larger multiplicative change must exceed the smaller by a factor of at least 1.115. Allowing a separate gain for each person still cannot explain that eye with unchanged waves and gain alone. This result describes the published sample under specific assumptions. It supplies no transferable voltage tolerance.

## A clinical comparison involving repeated ERGs

[Knickelbein et al.](https://doi.org/10.1080/09273948.2019.1697824) studied clinically stable birdshot chorioretinopathy. Eight left eyes were measured across visits 7–28 days apart. Five were measured twice on the same day 2–3.8 hours apart. Two participants contributed to both sets. Peaks were identified by software with manual corrections when needed. Separate observer marks and accepted sweep identities were unavailable here.

The targeted search on 30 December 2026 used the [archived NIH XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC7334071.1/PMC7334071.1.xml). The paper reports separate repeatability coefficients (RCs) on log amplitudes. These allow a check without joining plotted points or reconstructing people.

| Left-eye comparison | RC a | RC b | Minimum differential factor in at least one eye | Necessary relative allowance for shared additive error |
|---|---:|---:|---:|---:|
| [Across visits](https://pmc.ncbi.nlm.nih.gov/articles/PMC7334071/#T2), DA3 | 0.300 | 0.216 | 1.1024 | 4.87% |
| Across visits, DA30 | 0.198 | 0.150 | 1.0568 | 2.76% |
| [Same day](https://pmc.ncbi.nlm.nih.gov/articles/PMC7334071/#T3), DA3 | 0.200 | 0.106 | 1.1154 | 5.46% |
| Same day, DA30 | 0.075 | 0.079 | 1.0035 | 0.18% |

Each row stands alone. Values are rounded. They need not concern the same eye. The last column is a **model requirement** relative to the smaller observed amplitude on a date, never a measured marking error.

## Why the aggregate data suffice for this question

Assume the same eyes, positive amplitudes, common weights, base-10 logs and the paper’s [Equation 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7334071/#FD1). For each eye take x = log₁₀(A₁/A₀), y = log₁₀(B₁/B₀) using positive magnitudes. The coefficients are 1.96 times the root-mean-square (RMS) of x or y. The triangle inequality gives

```
max |x − y| ≥ RMS(x − y) ≥ |RMS(x) − RMS(y)|
                          ≥ (|RCa − RCb| − 0.001) / 1.96.
```

Subtracting 0.001 covers rounding both reported coefficients to three decimals. Raising 10 to this power gives a factor T. The standard-deviation wording in the text is secondary to the displayed equation for this calculation. If different eyes, weights or a different formula were used, revisit the bound.

Now allow a correction δ to both positive amplitudes at each visit. Let M be the smaller observed magnitude and require |δ| ≤ eM, e < 1. A positive gain alone on the corrected waves preserves their ordering. If it fits, the corrected larger-to-smaller ratio K is also fixed across dates. The observed ratio then equals K + (K−1)δ/M, so its fold change in either direction cannot exceed (1+e)/(1−e). This forces e ≥ (T−1)/(T+1). Changes in physiology, baseline, peak, reference, filtering or sweep selection can also break the gain-only explanation.

Run `python -B -S bird.py` to reproduce the rounded bounds. The optional `--xml PATH` checks the source digest and all eight RCs. [Code](bird.py) uses only published summary statistics. No eye-specific data or new clinical decision thresholds are inferred.
