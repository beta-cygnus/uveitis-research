# Were the two eyes of each animal telling different stories?

**Only two animals could distinguish the binary directions within a pair. They split one each way.** A pooled summary alone would miss this limitation. This exploratory comparison uses [Rodríguez-Bocanegra et al.](https://doi.org/10.1167/tvst.10.6.15) [S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8114007.1/tvst-10-6-15_s001.pdf) and [S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC8114007.1/tvst-10-6-15_s002.pdf). The animal and study condition link the records. [Physical side is disputed](README.md).

## Keep the same interval

From day 30 to day 90, 13 of 24 eyes have fewer hyperreflective foci. The outer nuclear layer (ONL) is thinner in 8/13 of these eyes and 6/11 other eyes. The pooled difference is +7.0 percentage points. The study groups differ. Excluding group 2, where all eyes thinned, gives 3/8 versus 3/8. Omitting one whole animal from the original comparison in turn yields a difference from −1.7 to +16.7 points. Ten omissions give a positive value, one a tie and one a negative value.

In 11 of 12 macaques only one eye has fewer foci. These 11 supply a within-animal comparison. The remaining animal has fewer in both eyes, with thinning in both. Keep that animal in the full denominator. Use strict decreases, with ties counted among non-falls.

| Outcome in the 11 pairs | Day 90 vs day 30 | Day 90 vs original baseline |
|---|---:|---:|
| Both eyes thinner | 5 | 5 |
| Neither thinner | 4 | 3 |
| Only the eye with fewer foci is thinner | 1 | 3 |
| Only its fellow eye is thinner | 1 | 0 |
| Thinner among eyes with fewer foci | **6/11** | **8/11** |
| Thinner among fellow eyes | **6/11** | **5/11** |
| Median paired difference in ONL change | +0.1 µm | −4.6 µm |
| Mean paired difference in ONL change | +1.95 µm | −5.24 µm |
| Range of that mean omitting one pair | −0.40 to +2.67 µm | −6.07 to −4.18 µm |

For each pair, subtract the fellow eye's ONL change from the ONL change in the eye with fewer foci. The within-animal comparison changes the question and the eligible set. The two eyes also differ in exposure. There is no causal estimate.

The second column of results intentionally moves **only** the ONL reference earlier, leaving the foci change at days 30–90. Five of 24 thickness directions switch. All eight eyes with both decreases in the aligned window still end below baseline. The earlier comparison folds change before day 30 into the outcome. It cannot establish when that change occurred. The two definitions answer different questions.

## Verify the source summaries before using the size of the change

A visual transcription and a separate extraction agreed on the 120 individual measurement cells. Three of 18 displayed S2 group means cannot be the simple average of the four corresponding printed rows, even granting ±0.05 µm on every row and on the displayed mean.

| ONL measurement | Four-row mean, µm | Displayed group mean, µm |
|---|---:|---:|
| Group 1 exposed, day 30 | 68.675 | 68.5 |
| Group 1 exposed, day 90 | 69.725 | 70.0 |
| Group 3 sham, day 30 | 50.250 | 51.8 |

This flags a weighting, transcription or source-version question. The grade of a lesion cannot be inferred from thickness alone. We keep the printed individual values without correcting any row. Before interpreting magnitudes, ask which fields and eyes contributed to each summary.

## How Bristol could use the result

Put the whole roster, both dates, all outcomes and a separate eligibility flag for each field in the same review. Report how many animals can actually discriminate the proposed directions and how many carry the signal. Keep an earlier reference visible as a separate sensitivity analysis. Changes in OCT foci and thickness provide a test of that process. Neither measurement supplies an independent visibility score, a definitive injury grade or an electrical outcome.

Run `python -B -S matched.py` here to recompute counts from grouped sign patterns and to compare sums with means. Use `python -B matched.py --source S1.pdf S2.pdf` with pypdfium2 for the original row checks and continuous differences. [Calculation](matched.py) · [Cohort and overlap](README.md)
