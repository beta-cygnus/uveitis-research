# Can a misplaced trough explain both mouse amplitude changes?

**No, under the cited definitions and common averaging.** An error at the shared trough cancels. The mean voltage from baseline to positive peak still falls at every dark strength. Even a single multiplicative gain change at unchanged input fails to fit all three mean ratios. Different effective inputs, different gains across units or strengths, shifted baselines and selective recording loss remain possible.

[Ahmed et al. 2020, Electroretinography](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0227524) refers to [Ahmed et al. 2018, ref. 31](https://pmc.ncbi.nlm.nih.gov/articles/PMC6528831/). With baseline Z, negative trough T and major positive peak P, the cited amplitude magnitudes are a = Z − T and b = P − T. Thus **b − a = P − Z**. This derived feature retains peak and baseline errors. It requires a common trough on the same underlying records with the same weights. It is neither a third independent measurement nor a measure of a specific cell population.

## Group-means check

Use the PBS panels of [Figure 7A](https://doi.org/10.1371/journal.pone.0227524.g007). Convert a and b to µV separately before subtracting. The legend places the follow-up at week 3 and the text at week 4. Keep the timing unresolved.

| Dark level | Earlier mean b−a, µV | Later mean b−a, µV | Fall in mean, µV | Fall allowing ±3 px, µV | Later / earlier mean allowing ±3 px |
|---|---:|---:|---:|---:|---:|
| −20 dB | 118.1 | 91.4 | 26.6 | 18.2–35.2 | 0.7090–0.8422 |
| −10 dB | 120.3 | 80.9 | 39.4 | 30.2–48.7 | 0.6080–0.7408 |
| 0 dB | 185.9 | 82.2 | 103.7 | 93.8–113.7 | 0.4006–0.4835 |

Ranges are rounded outward. For one common multiplicative gain the three ratios would have to coincide. The first and last are disjoint even at ±4 pixels. This checks a different assumption from [shifting the stimulus](../../leads/harvard/README.md). It does not rule out changing optical input or show tissue damage.

An additional check is fragile. One positive gain plus one constant offset must preserve the order of the dim and bright means. The order reverses at the chart centers. At ±3 pixels the later reversal is guaranteed by just **0.019 µV**. At ±4 the ordering argument no longer suffices. Do not use this as evidence against general baseline error.

## Conditional counts and replay

Only if the same eight equally weighted units contributed both waves at both times with sample SD bars can we bound the number showing a decline. At 0 dB at least **4 of 8** must decline at nominal readings and **3 of 8** at ±3 pixels. The other two strengths each require at least one. These lower bounds need not be attainable together. There is no verified assignment to animals, eyes or tissue findings.

For mean decline d > 0 let s be the sum of the four SDs. The sample SD of the paired decline is at most s by the triangle inequality. With n = 8, the sum of positive declines is at least nd. Applying Cauchy–Schwarz to those terms yields a count of at least the ceiling of n²d² / [nd² + (n−1)s²]. No covariance estimate is needed.

The [replay](trough.py) uses the [independent TIFF readings](../../leads/harvard/Reading.md) and [both sets of heights](../../leads/harvard/Heterogeneity.md). A full span is 200 µV in 449 pixels for a and 400 µV in 478 pixels for b. For each level vary both axis ends, two bar tops and both caps per wave in their own row coordinates. The scale factor uses the perturbed tick span, with the same zero for both means of a wave. The decline, ratio of means and d/s attain their bounds at corners because each is fractional linear in any one row with other rows fixed and positive denominators throughout. The code evaluates 4,096 corners per level. This is a reading sensitivity, not a confidence band.

Before reproducing the feature on local records, verify shared peak definitions, actual eye pairing and recording quality. These published summaries cannot establish them. Numerical chart data adapted from Ahmed et al., 2020 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
