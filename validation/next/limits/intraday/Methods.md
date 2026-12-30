# Source chronology and reproducibility

**30 December 2026 UTC.** The [Melbourne release](https://doi.org/10.26188/24138420.v2), dated 13 November 2023, was already indexed as D134 in the project's earlier search. D133 and D135 are related versions. This follow-up examined the two public workbooks, joined the measured records by subject and side, and tested the linked responses. The [2025 rat study](https://doi.org/10.3389/fmed.2025.1502787) was a separate result from a targeted Europe PMC search for repeatability of electroretinography. The [human](Plan.md) and [rat](RatPlan.md) plans are exploratory. The search was selective.

## Human repeat within one visit

[Tran et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC10836541/#sec0465) describe repeated monocular photopic RETeval with a skin electrode. Controls were tested approximately two hours apart. The flash setting was 85 Td·s and flicker 28.3 Hz. The release does not establish electrode replacement, repeated reader marks, a common raw trace or an explicit trough reference for each record. We used the control series only. We cannot establish which omitted cases reflect exclusions or exactly which records entered the publication.

* The [revised workbook](https://ndownloader.figshare.com/files/43121452) and [original](https://ndownloader.figshare.com/files/42348729) have identical populated ERG and OCT control cells. The revised demographic sheet holds 21 controls. All 17 paired ERG keys and 15 paired OCT keys match this roster by ID and tested eye after removing spaces from IDs. There are 10 right and 7 left ERG records. All signed a amplitudes are negative and all b and flicker amplitudes positive. Each a time precedes b.
* In `Ctrl ERG Data` rows 2–18 use D,F,H then J,L,N. In `Ctrl OCT Data` use I,R for outer nuclear layer and K,T for total retinal thickness. [human.csv](human.csv) contains only group summaries. For each endpoint, the three totals are the sum before, the sum after and the sum of absolute changes in tenths of a µV. Divide by 170 for means in µV. Counts ending in 105 through 120 use reciprocal ceilings 1.05 through 1.20. The “fail” suffix gives the relative allowance in percent. Participant-level observations are read only in memory during optional workbook replay.
* Normalize the six amplitude columns to one decimal in µV before exact rational comparisons. Every XML numeric token differs from the corresponding tenth by at most 6 × 10⁻¹⁵ µV. For the alternative B-only analysis one rounded ratio is exactly 10/11, the inclusive lower limit. Treating the extra serialization digits as exact would put this one ratio just below the limit and change 8/17 to 9/17. The D-based count is unchanged.
* The 17 effective D factors range from 0.680 to 1.677, median 0.972. The corresponding u range is −9.19 to +12.22 µV. For one scale over all 17 unchanged D values, an equal tolerance of at least 22.18% per D reading is necessary. In contrast, fitting each person's A and B with their own scale and **no** offset fails in 4/17 at 10% allowance on each amplitude. These are different null models.

## Rat printouts by code and side

[Chen et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12279882/#sec4) describe simultaneous bilateral corneal recordings with a repeat after seven days. [The supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12279882.1/Data_Sheet_1.pdf) shows **12 and 20 July 2023**, eight calendar days apart. The manuscript describes trough-to-peak amplitudes. The N, a and b marks in the illustrated reports support using A from N to a and B from a to b. The analysis is conditional on that convention throughout. Use the printed “3.0” setting without inferring a conversion between devices.

We transcribed [dark.csv](dark.csv) and [light.csv](light.csv) manually from the channel tables, then reviewed the dark tables again. The page column numbers the PDF from one. The code column retains the numeric suffix. Day and time follow the tested line, 24-hour clock. R/L indicate channel 1 R-1 and 2 L-2. The at and bt fields are times in ms, a and b are positive amplitudes in µV, ba is the printed quotient and f is N1–P1 flicker distance in µV. The two light A values printed in nV on pages 11 and 28 were divided by 1,000. Reported printing precision varies. The dark quotient check assumes about three significant figures for amplitudes and two for ratios, allowing omitted trailing zeros.

| Link rule | Codes | Detail |
|---|---|---|
| Stable complete subject header | 1, 3, 4, 6, 7, 8, 13 | Pages 1–28. Both flash conditions and flicker, paired by matching code and test timestamp within visit. Pages 11 and 12 reverse the usual order. |
| Stable alphanumeric code | Above plus 2 and 5 | Pages 29/32 and 30/33 retain the code but a date in the subject line changes. Dark only. |
| Numeric suffix only | Above plus 9 | Pages 31 and 34 appear to read CHEN and CEHN respectively. Identity uncertain. Kept separate. |

Thus all 34 pages are accounted for. The primary alphanumeric comparison includes nine matched codes, with the other two rules shown as sensitivity analyses. The initial plan called for separating ambiguous keys. The exact tiers were set after reading the headers. The numeric-only mean contrast also equals the difference of the full available date means, which does not require individual linkage. Among all 120 seven-code subsets of those ten numeric slots, mean right B changes span −14.80 to +19.36 µV. These are overlapping alternatives, not probabilities. No reasons for missing light-signal pages or accepted sweep membership were recovered.

[Published Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12279882/#tab1) reports initial right dark A and B means 15.64 and 52.4 µV with ten eyes. The ten printed rows give 15.404 and 50.90. Restriction to the seven full headers gives 15.806 and 52.46. Their initial right a and b timing means (18.14 and 54.71 ms) and population SDs (4.09 and 7.07 ms) match the displayed values. The ten rows give 18.60 and 55.10 ms. This does not establish the publication's analysis roster. No entry was changed to force agreement. The photopic right D was negative on both dates for code 1 and became negative at the second recording for code 8. The signed interval test retains both. All dark D values were positive.

## Exact test

For each tracked endpoint X at each visit, construct an interval [X−qR, X+qR]. For direct D use R = |D|. For separate relative variation of A and B, use R = A+B. For flicker use R = F. With positive g, let the two intervals be [l₀,h₀] and [l₁,h₁]. Feasibility requires g l₀ ≤ h₁ and g h₀ ≥ l₁. Intersect all such conditions with g > 0. This works even if an interval crosses zero. It allows independent deviations at each endpoint, and unconstrained shared offsets for each flash. For all-positive endpoints with direct tolerances, if the largest and smallest ratios differ by a factor H, the minimum q is (√H−1)/(√H+1). We check agreement of this formula with the interval calculation.

## Replay

Run with Python 3.10+ from this folder. The first two checks need no external data. Local imports use normal script execution.

```
python -B -S repeat.py
python -B -S trough.py
python -B -S repeat.py --book REVISED.xlsx --earlier ORIGINAL.xlsx
python -B -S repeat.py --pdf Data_Sheet_1.pdf
```

[repeat.py](repeat.py) verifies the locked human aggregate and checks arithmetic consistency offline. With the supplied workbooks its [source reader](melbourne.py) verifies the two hashes, checks the subject and eye links and regenerates all 57 aggregate entries in memory for exact comparison. The rat replay validates frozen input tables, counts, timing and the overlap of dark ratio rounding intervals. Its PDF option verifies the original file hash only. Rat transcription still requires visual review. [trough.py](trough.py) also supports a [pixel check](Trough.md).

Derived data from Katie Tran and colleagues, University of Melbourne, [release v2](https://doi.org/10.26188/24138420.v2), and Hong Chen and colleagues, [Frontiers in Medicine](https://doi.org/10.3389/fmed.2025.1502787), both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include selecting controls, transcription, unit and sign conversion, key matching, de-identification and derived numerical comparisons. No original images, workbooks or participant-level human data are included.
