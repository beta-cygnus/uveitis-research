# A second Oxford archive tests the DA10 reversal

**A falling b-wave and a rising estimated peak need not go together.** They moved in opposite directions in both DA10 eyes of the second [Sourd primate](../sourd/README.md). In this mouse archive the two measurements moved in the **same direction in all 62 eyes with matched records**, falling in 60 and rising in two. The two eyes per mouse are dependent. This is an exploratory comparison between studies of different retinal conditions, with no test of treatment effects or transfer of thresholds.

For Bristol, this changes the question to ask of an existing report. Does keeping the estimated peak alongside the b-wave change the direction of the result for this specific strength, eye and interval? Here it does not at DA10. The imaging tables support a separate conditional count, with no documented link between a particular electrical trace and a particular structural change.

A [three-date comparison](Trajectory.md) checks whether a result at months 1 and 3 holds at month 6. On the same 49 eyes eligible across three dates and two strengths, the changes agree end to end but four eyes show opposing directions in shorter intervals.

## Which eyes and dates?

[Orlans et al. (2021)](https://doi.org/10.1038/s41467-021-25204-3) report an Oxford mouse study of inherited retinal degeneration. [Supplementary Figures 3 and 4, PDF pages 5–6](https://pmc-oa-opendata.s3.amazonaws.com/PMC8368061.1/41467_2021_25204_MOESM1_ESM.pdf#page=5) specify visits, sides and two cohorts of 17 mice. Use months **1 and 3** in both cohorts. Month 1 is a follow-up, not an untreated baseline.

| Cohort here | Source ERG sheets, earlier → later | Complete labelled mice | OCT sheets |
|---|---|---:|---|
| A | S4a → S4c | 15 of 17 | S3a → S3g |
| B | S4b → S4d | 16 of 17 | S3b → S3h |

Use the explicit mouse code and eye role in S4. Each wave and each eye must have the same code and all nine strength rows. Both earlier sheets contain one filled but unlabelled mouse slot. The later A sheet has one labelled but empty slot. The later B sheet has one filled but unlabelled slot. Do not infer that unlabelled slots at two dates belong to the same animal. The check retains 31 different codes and both eyes of each. On the stated roster of 68 eyes, six have no verified pair. Even if those six all gave opposite directions, the DA10 count could be at most 6 of 68 under the same conventions.

## How sensitive is the comparison?

At a common strength, take the printed positive a amplitude as trough magnitude and calculate P = b − a, conditional on the [shared-trough convention](https://pmc.ncbi.nlm.nih.gov/articles/PMC9192408/). The figures do not verify every waveform marker. Do not form P from main Figure 6d–e, where a and b are summarized at different strengths.

| Log strength in S4 | Eyes with positive a and b at both visits | Both down | Both up | b down, P up | b up, P down |
|---|---:|---:|---:|---:|---:|
| 0 | 60 | 57 | 3 | 0 | 0 |
| 1 (DA10) | 62 | 60 | 2 | 0 | 0 |
| 1.4 | 62 | 57 | 3 | 2 | 0 |

There are no directional ties in the retained comparisons. At DA10, all starting and later P values are positive. Every DA10 direction also survives a hypothetical ±0.5 µV change to each raw component at either visit. At log 1.4, one of the two positive ΔP values is only 0.889 µV. None of these choices certifies trace quality or instrument precision.

[The replay](check.py) prints all nine strengths. Its `SIGNS` columns count eyes with a nonpositive a or b at either visit, then eyes with nonpositive P among the retained records, then the four directional counts in table order. Keep signed P. Excluding nonpositive a or b is a calculation restriction, not expert acceptance. At the six dimmer levels, 3 to 27 of 62 fail this restriction and some retained P values are nonpositive. No physiological interpretation of those rows is attempted.

## What can be learned without joining OCT by column?

The eight regional measurements per eye in S3 have **no matching mouse codes**. An eye role plus a column number cannot identify an eye. Compare mean photoreceptor layer thickness across the eight sites in each printed column. Allow any ordering between visits and across modalities. The following calculation is conditional on the same set of 17 eyes contributing within each cohort and side, including slots whose values are unknown.

| Stratum | Both DA10 quantities fell | Minimum also thinner using printed values | Minimum also thinner with uncertain zeros and rounding |
|---|---:|---:|---:|
| A right | 14 | 13 | 11 |
| A left | 15 | 15 | 14 |
| B right | 15 | 12 | 7 |
| B left | 16 | 16 | 16 |
| **Total** | **60** | **56** | **48** |

For the last column, treat an eye-date containing any zero as entirely unknown. Permit ±0.5 µm on each remaining printed thickness. Let X count earlier known eye means more than 1 µm above the largest known later mean. Let Y count all known later means. Every member of both sets must have thinned. If Z eyes show both electrical declines, **at least max(0, X + Y + Z − 34)** satisfy all three conditions. This follows by counting the three complements within 17. No distribution, ordering or independent-eye assumption is required. For the middle column retain printed zeros and require only a strictly positive difference.

For example, B right has 16 earlier and 12 later columns without zeros. Fourteen earlier means exceed the highest retained later mean of 24.125 µm by more than 1 µm. At least 14 + 12 + 15 − 34 = 7 eyes therefore satisfy all three conditions under the common roster. The replay stores cohort-side, uncertainty flag, earlier and later usable counts, largest usable later mean, X and Z in `OCT`.

**Why check zeros?** Comparing corresponding positions within the OCT tables only, all 34 month-1 means in cohort A agree with Figure 6a to within 0.01 µm. At month 3, 33 of 34 do. S3g column L contains three zeros and averages 5.25 µm versus 9.88 µm in Figure 6a cell L5. Column order is unverified. Both numbers lie below the 30 µm later maximum in that stratum. The calculation uses S3, and the uncertainty check treats the whole column as unknown.

**Roster sensitivity.** If up to one member of the later set and one of the electrical-decline set per stratum could lie outside the earlier roster, reduce Y and Z each by one for a conservative bound. The uncertainty result falls from 48 to 40. Without a roster constraint the lower bound is **zero**. Even the stronger conditional bound identifies no individual OCT-to-ERG pair and cannot show a correlation or its cause. No independent inflammation or visibility grading is available from these sheets.

**Practical relevance.** A [Bristol–Oxford study by John et al., Figure 1C](https://pmc.ncbi.nlm.nih.gov/articles/PMC13370167/#fig1) reports 12-month retinal thickness for six mice per group. Its [Figure S1C](https://pmc-oa-opendata.s3.amazonaws.com/PMC13370167.1/mmc1.pdf#page=3) reports 12-month ERG for five and three mice. These are appropriate separate denominators. A combined comparison would also need the intersection of the two sets and eye labels. Matching study and age alone cannot establish it.

## Reproduce

Run `python -B -S check.py` for the saved aggregate counts and bounds. To verify them against the [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC8368061.1/41467_2021_25204_MOESM4_ESM.xlsx), add `--book PATH_TO_XLSX`. Optional `--captions PATH_TO_PDF` verifies the exact supplement file by SHA-256. The mapping of panels to dates and eye roles is a visual reading of pages 5–6. The script uses only the Python standard library and never writes individual measurements. Adapted aggregate calculations from Orlans et al., © 2021 The Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

[Independent cross-check, per-animal counts and anonymous-column assumptions](Other.md)
