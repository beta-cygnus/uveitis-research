# Would requiring an OCT scan change the ERG comparison?

**In this archive the two subsets point in opposite directions.** Across 32 eyes with two ERGs the cohort contrast was +1.17 µV. Restricting to eyes with both OCT measurements gives +2.20 µV. Among the ten ERG pairs left out by that restriction the observed contrast was −1.55 µV. Each subset uses actual paired ERGs. No missing scan or amplitude is estimated.

[Tran et al.](https://doi.org/10.3233/JPD-230293) studied Parkinson's disease and controls. [Source and checks](erg/README.md). This is an independent test of the analysis procedure. It cannot show that the same pattern occurs in uveitis. Our exploratory subset comparisons differ from the study's original questions.

## Count first, then calculate

The revised [source workbook](https://doi.org/10.26188/24138420.v2) records one tested eye per person. Within each cohort, join by study code and tested side. Check both dates or, here, both measurements within a single visit. Define OCT completeness as all nine thickness entries present on each occasion. Keep missing measurements distinct from a negative finding.

| Available record | Controls | Parkinson's disease | Total |
|---|---:|---:|---:|
| Listed in the cohort | 21 | 16 | 37 |
| Both ERGs | 17 | 15 | 32 |
| Both ERGs and a matching OCT key | 13 | 10 | 23 |
| Both ERGs and complete OCT | 13 | 9 | 22 |
| Both ERGs without complete OCT | 4 | 6 | 10 |

Write P = b − a with a the positive trough depth and b the rise from that trough. Compare each person's second P with their first. Take the mean change in the Parkinson's cohort minus the mean change in controls. The association of scan completeness with change is descriptive. Restricting the analysis shifts the estimate by **+1.03 µV**. The result is sensitive to inclusion and to the amplitude convention. Even the complete ERG contrast crosses zero when one person at a time is omitted in the [original-row analysis](erg/README.md). We do not infer why the subsets differ.

### Arithmetic check

For each cohort subtract the sum of changes among the retained participants from the corresponding sum in all ERG pairs. Divide by that cohort's omitted count before contrasting the two cohorts. Each full mean equals its own size-weighted average of retained and omitted means. The proportions retained differ across cohorts, so one common weighting of the two contrasts would be incorrect.

Run `python -B -S coverage.py` here to reproduce the calculation from [cohort sums](erg/aggregates.json). The [source replay](erg/README.md) independently checks eye keys, eligibility, missing values and both workbook releases. Summaries adapt [Tran et al.'s data](https://doi.org/10.26188/24138420.v2) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Bristol decision

If the original question concerns all qualified ERGs, keep the full electrical population visible. For the distinct joint imaging question, show the people or animals remaining after matching eligibility, visit, side, field and quality. Report the same electrical contrast for the omitted subset when supported. A smaller, apparently clearer result can describe a different group. Do not convert a missing follow-up into a zero or use the other eye as the later measurement.
