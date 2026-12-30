# When the bright spots fall, is the retinal layer thinner?

**Eight of 24 eyes from seven of 12 macaques had fewer hyperreflective foci and a thinner outer nuclear layer between days 30 and 90.** Thinning was also common when foci did not decrease. The direction of the comparison depends on one tie. This is a check of two OCT measurements in healthy animals following an ocular intervention. It cannot establish inflammation resolution or retinal injury.

## Which records match?

[Rodríguez-Bocanegra et al., 2021](https://doi.org/10.1167/tvst.10.6.15) provide [foci counts in S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8114007.1/tvst-10-6-15_s001.pdf) and [layer thickness in S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC8114007.1/tvst-10-6-15_s002.pdf). Each lists the same 12 animal numbers and three groups, with one sham eye and one exposed eye per animal. Both dates are present for all 24 animal–condition pairs. We used each individual row as printed and skipped the summary columns.

**Physical side is unresolved.** The [abstract](https://pubmed.ncbi.nlm.nih.gov/34111260/) and [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8114007/#tbl2) assign exposure to left eyes. [Materials and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC8114007/#sec2-3) assigns it to right eyes. The appendices use condition labels. The join assumes these labels refer to the same physical eye throughout both tables. No correction resolving the conflict was found in the [metadata checks](sources.csv) on 30 December 2026 UTC.

## Comparing the printed values

A fall means a strictly smaller value on day 90. A tie stays in the comparison group. The denominators below count eyes, with two contributed by each animal.

| Condition | Thinner when foci fell | Thinner when foci did not fall |
|---|---:|---:|
| Sham | 6/10 | 0/2 |
| Exposed | 2/3 | 6/9 |
| Combined | **8/13** | **6/11** |

Five of the eight joint decreases occurred in group 2, where **every eye was thinner**. In the exposed eyes the two proportions are identical. In the pooled comparison they differ by +7.0 percentage points. No independence or statistical significance is assumed.

* **One tie matters.** Allow ±0.05 around each printed value in its own units, a rounding sensitivity only. All eight joint decreases survive. One eye with a thicker layer has identical printed foci counts. If it had a small underlying fall, the comparison would be 8/14 versus 6/10, a difference of −2.9 percentage points.
* **Equal totals do not verify the side.** A consistent renaming of left and right changes nothing. As a deliberate mismatch, swap the two condition columns of S2 alone for every animal. The total happens to remain eight eyes in seven animals, but one animal enters and another leaves that set. Allowing such a swap separately for each animal yields seven to nine eyes in six to eight animals. Neither scenario implies a source error in the tables.
* **The identity link matters.** As a simulation, remove only the animal numbers linking the two outcomes. Keep both eyes together, keep both dates, and match only within the original four-animal groups. Across 24³ alignments, the possible joint decreases are seven eyes in six animals or eight eyes in seven animals. The former gives 7/13 versus 7/11, a difference of −9.8 percentage points. These are possibilities, without probability weights. The row numbers identify the observed result.

## What this would change for a lab

Keep the original eye key and record ties. Check whether the comparison survives within each group. [Three independent masked examiners](https://pmc.ncbi.nlm.nih.gov/articles/PMC8114007/#sec2-7) counted foci. The authors report an intraclass correlation of 0.81 in the outer nuclear layer and below 0.40 in the outer retina. These are judgments of features. The records lack independent field-readability scores. The [thickness grid](https://pmc.ncbi.nlm.nih.gov/articles/PMC8114007/#sec2-8) and foci counts do not establish exact spatial correspondence. The paper also reports that precise OCT-to-histology alignment was unavailable. Keep [Q1–Q3](../../PLAN.md) open.

**Avoid double counting.** The [2025 safety report after Figure 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11781330/#fig5) explicitly points to this 2021 paper for foci and to the [2024 paper](https://doi.org/10.1016/j.xops.2024.100516) for atrophy. Treat the three as linked reports. They do not provide an individual crosswalk. [Study design](https://pmc.ncbi.nlm.nih.gov/articles/PMC11781330/#sec2-1) lists 34 animals overall but 22 and 18 by study. Its [ERG measurements](https://pmc.ncbi.nlm.nih.gov/articles/PMC11781330/#sec2-4) were restricted to Study A, with an untreated fellow eye. The bilateral exposed–sham design in the 2021 tables resembles Study B. Do not attach the reported ERGs or cell grades to these rows.

Run `python -B -S check.py` for the [aggregate replay](check.py). To re-read the original individual cells run `python -B check.py --source S1.pdf S2.pdf` with pypdfium2 installed. This verifies the exact source files before extraction. No study files or individual measurement rows are redistributed.

[Within-animal comparison and source discrepancies](Matched.md) · [Reproducible check](matched.py)
