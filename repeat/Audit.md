# Which rabbit recordings are actually paired?

**Use the script-defined pair for an arithmetic check. Its elapsed time and recording quality remain unresolved.** This independent source audit followed the amplitude plan. The linkage, timing ranks and comparison of agreement formulas below are post hoc diagnostics.

## Source and units

[Luebke, Anton & Bach (2017), pp. 157–161, Figs. 1–6](https://doi.org/10.1007/s10633-017-9582-1) describe five healthy, untreated rabbits measured binocularly at baseline and ten days later. Each plotted response averages five trials. Peak detection was automatic, with unreliable peak selection possible at low strengths. The [Figshare deposit by Bach, v1](https://doi.org/10.6084/m9.figshare.4246982.v1) contains a peak workbook and two R scripts. The plotting script `v-log-i.R`, lines 24–30, explicitly maps `PeakP1Ampl` to b-wave amplitude in µV and strength to cd·s/m². The workbook supplies neither the full traces nor an explicit per-trace quality verdict.

* `load.R`, lines 38–60, keeps scotopic rows with episode number above 8, numbers distinct episodes in first-appearance order within `subjectPIZ`, then retains the first two. Its typo substitution matches no retained ID. After filtering, 330 rows cover three blocks × five IDs × two eyes × 11 strengths. The first two contribute 220 rows. No repeated key needs averaging. The excluded earlier block has fewer strengths and only four matching IDs.
* The selected dates differ by 31 days for three IDs and 32 for two. Their first recorded ages are 12.1–12.4 weeks, whereas the [article abstract](https://pubmed.ncbi.nlm.nih.gov/28303363/) reports ages 8–10 weeks. One ID's birth date changes in the middle block. The last two blocks are ten days apart and carry *prae/post* labels whose meaning the deposit leaves unexplained. No intervention or control status can be assigned to that alternate comparison.
* Within both adjacent pairs, matching the numeral in the name field instead of the authors' ID exchanges two links. This is a sensitivity check only. Neither the date nor the name discrepancy justifies silently relabelling records.

## Independent clues

The Results on p. 159 single out a left-eye a-wave outlier at 0.01. The only negative a-wave there across the three eligible blocks is in that eye in block 1. The discussion of Fig. 2 notes greater spread in session 2. Across-eye a-wave sample SDs at strength 10 are 11.1, 41.6 and 38.9 µV in order. These are descriptive checks with paired eyes.

Fig. 6 reports relative b-wave agreement limits of 13–18% above strength 1. The helper in `load.R` lines 27–30 computes 1.96 times the **mean sample SD within two-value pairs**, equal to 1.96 times mean absolute difference divided by √2. For comparison we divide this value by the mean of all 20 amplitudes per strength. The paper's methods on p. 158 describe a different calculation, mean difference ± 1.96 times the **sample SD of differences**. For blocks 1→2 at strength 3, that second half-width divided by the same mean is 25.60%. The deposited scripts omit the figure-specific calculation for Fig. 6. Agreement with the caption is corroboration only.

| Eligible pair and link | Relative helper at 3 | At 10 | Flags at 3 and 20%, in ten eyes |
| --- | ---: | ---: | ---: |
| 1→2 by ID | 13.06% | 15.33% | 0 / 1 / 1 |
| 1→2 by name numeral | 20.63% | 14.43% | 0 / 1 / 1 |
| 2→3 by ID | 27.02% | 19.88% | 3 / 1 / 3 |
| 2→3 by name numeral | 27.02% | 19.88% | 4 / 1 / 3 |

Flag order is same-eye decline, final amplitude below fellow, decline in the eye-to-fellow ratio. Each uses a ratio ≤0.8. The dates, alternative links and eyes reuse the same five animals. These comparisons cannot estimate an independent error rate.

**Quality caveat.** In the authors' selected pair, both nonzero flags occur in one eye. Its rabbit ranks first for both absolute final inter-eye P1 time gap (maximum 24 ms) and largest absolute same-eye P1 time shift within a rabbit (maximum 32 ms). These ranks warrant checking the traces if available. They establish neither a recording error nor functional damage. We excluded no eyes based on this check.

## Offline corroboration

With the unmodified [v1 workbook](https://ndownloader.figshare.com/files/6925979), run `python corroborate.py allDataTestRetest.xlsx`. Python standard library only. The script checks the file fingerprint, rebuilds the pairings and checks aggregate results without writing observations or running any R code.
