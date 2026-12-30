# A worse group threshold while more eyes become measurable

**Review the same eyes and report who could complete the test.** In a Kiel mouse study of experimental autoimmune uveitis (EAU), the median measured contrast threshold rose from 5.555% to 25.525% between days 13 and 18. A higher threshold means more contrast was required. Yet of the only two eyes with numeric thresholds twice, one required less contrast and one the same amount. Four additional eyes became measurable. Their higher thresholds changed the reported median.

[Markus Stöcker’s dissertation at Kiel University](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=78) provides mouse, eye, visit, group, fundus grade, behavioural acuity and contrast. We matched those labels within this independent EAU study. It supplies **behavioural visual function**. It has no corresponding individual ERG series, independent injury grades or masked field-visibility judgments.

**A different reference date changes the wording.** All eight returning eyes were below their day-10 acuity at day 18. Their average nevertheless increased from day 13 even allowing for floor values and leaving out any one mouse. [What happens to failed contrast tests?](Contrast.md) · [Reference-date check](Behavior.md) · [What OCT can add](OCT.md) · [Effect of conflicting tables](Sensitivity.md) · [Related EAU reports](Search.md)

## Who contributed?

The [appendix, PDF pages 78–84](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=78), contains 147 distinct eye-visits. In the EAU group 16 mice contribute 112 observations. Four controls contribute 35. Each control visit includes seven eyes after one pre-existing corneal opacity exclusion (PDF p. 30). EAU participation decreases by design (pp. 28, 33). Follow-up ends for different mice at different visits. The first visit has inconsistent day labels, 0 in the results and 1 in the appendix legend. We call it entry and use the unambiguous intervals below.

| EAU visit | Eyes | Mice | Acuity below floor | Numeric contrast | No contrast detection | Contrast untested |
|---|---:|---:|---:|---:|---:|---:|
| Entry | 32 | 16 | 0 | 28 | 0 | 4 |
| Day 7 | 32 | 16 | 0 | 30 | 0 | 2 |
| Day 10 | 24 | 12 | 2 | 22 | 2 | 0 |
| Day 13 | 16 | 8 | 13 | 2 | 14 | 0 |
| Day 18 | 8 | 4 | 2 | 6 | 2 | 0 |

Acuity is reported in cycles per degree (cpd). Zero codes a response below 0.061 cpd. Contrast codes 999 and 777 indicate no detection at the stated maximum and no test, respectively (p. 84). Neither is a numeric threshold. Of 112 EAU eye-visits, 106 had a contrast test and 88 have a numeric result. The study relates contrast reportability to acuity (pp. 39–40) and reports unmasked functional assessment (p. 59).

## Same-eye changes

Every later eye has an earlier record. The table counts eyes with higher recorded acuity over the interval. Eyes below the floor on both dates stay in the denominator and have unresolved direction.

| Days | Eyes paired / earlier | Mice paired | Higher acuity when fundus grade fell | Higher acuity when grade held or rose | Numeric contrast both dates |
|---|---:|---:|---:|---:|---:|
| 7–10 | 24/32 | 12 | No grade falls | 4/24 | 20 |
| 10–13 | 16/24 | 8 | 0/1 | 1/15 | 2 |
| 13–18 | 8/16 | 4 | 3/4 | 1/4 | 2 |

**Days 13–18.** Four eyes of two mice rose above the acuity floor. One other mouse had a lower reading in one eye and a tie in the other. Both eyes of the fourth mouse stayed below the floor. One double-floor eye lies on each side of the grade comparison. With only four animals and repeated observations, these counts do not support a population estimate.

* The four eyes gaining measurable acuity are precisely the four with newly numeric contrast. Each new threshold exceeds every value from the two eyes measurable twice. The median threshold on the latter pair alone goes from 5.555% to 4.275%. Neither eye had a lower fundus grade. A changing threshold median cannot establish deterioration in an individual eye.
* Even using **the same eight eyes** at both dates, subtracting the two acuity medians yields +0.244 cpd with the source's zero coding. The median of the eight paired changes is +0.107 cpd. These answer different questions.
* Replacing every below-floor reading independently by a value between 0 and 0.061 cpd gives conservative limits of **+0.183 to +0.244** for the difference of medians and **+0.0765 to +0.1375** for the median change. We take the median of each set of lower and upper change bounds separately. The two intervals remain disjoint. These are coding bounds, without a statistical confidence interpretation.

## What the grades permit

[The six-level fundus scale, PDF p. 24](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=24), combines inflammatory signs and lesions. The highest grade can include detachment, atrophy or vitreous haemorrhage. The three-level OCT scale on p. 26 combines vitreous findings and structural changes. Its highest code can also mean the view was lost. The images on pp. 25 and 27 illustrate grades without longitudinal eye keys. A lower fundus grade alone cannot establish resolving inflammation with persisting injury.

The individual appendix lacks an OCT column. The day-specific fundus counts match Table 5, with 15 mild and 25 higher nonzero observations across visits. Table 10 groups these as 16 and 24. We use the individual grades here. For day 18 the appendix and Table 7 give maximum acuity 0.397 cpd, whereas the prose on PDF p. 37 gives 0.519. No record was edited to match a summary.

**For Bristol**, a retrospective report should show the number of eligible eye pairs, the number measurable twice and the number becoming measurable. Where the claim concerns a typical eye's improvement, report the distribution of within-eye changes. Preserve the reason for a missing threshold. In this example the two persistently measurable eyes cannot answer the specific question about eyes with a lower fundus grade.

## Reproduction

[Exploratory plan](Plan.md) · [Calculation](check.py) · [Aggregate inputs](aggregate.json)

Run `python -B -S check.py` for the aggregate checks. To reproduce directly from the original PDF with pypdfium2 installed, run `python -B check.py --pdf PATH_TO_PDF`. The reader checks the file digest, extracts table cells by position, checks group consistency and key uniqueness, matches on mouse and side, then verifies all aggregates in memory. Two independent extractions agreed on all seven analysis fields for all 147 records. Original rows and images are excluded.

The aggregate visit arrays list eyes, mice, bilateral mice, median acuity in thousandths of cpd, acuity below floor, numeric contrast, no detection and untested. For each interval the grade rows are lower, equal and higher, each with counts for acuity higher, lower, tied above the floor and below the floor twice. Numeric contrast arrays count both dates, earlier only, later only and neither. Late threshold medians are stored in hundredths of a percentage point.
