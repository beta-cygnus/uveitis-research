# Can one calibration history explain all three dates?

**One shared history fails. Two possible histories suffice if each mouse can choose either one.** The choice is fitted after seeing the observations. This establishes a limit on interpretation. It does not show that any calibration changed.

Use the [same 49 eyes of 27 mice](Trajectory.md) from [Orlans et al.](https://doi.org/10.1038/s41467-021-25204-3), both dark strengths and months 1, 3 and 6. The [S4 workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC8368061.1/41467_2021_25204_MOESM4_ESM.xlsx) and [figure, p. 6](https://pmc-oa-opendata.s3.amazonaws.com/PMC8368061.1/41467_2021_25204_MOESM1_ESM.pdf#page=6) supply the amplitudes and visit labels. At each date multiply both the trough magnitude A and b by the same positive factor. The conditional peak P = b − A scales with them. Add no other error. Ask whether b and P can change in the same direction in **all 294 comparisons** across eyes, strengths and date pairs, including those already in agreement.

## A constructive check

Set the month-1 factor to one. Require the ratio between **every pair** of dates, including months 3 and 6, to stay between 1/G and G. The following two sequences meet that condition at G = 1.054.

| Sequence | Month 1 | Month 3 | Month 6 |
|---|---:|---:|---:|
| First | 1 | 0.98 | 0.96 |
| Second | 1 | 1 | 1.054 |

Assign just one sequence to each mouse, using it for both strengths and every included eye. Three mice work only with the first of these choices, two only with the second and 22 with either. No ties are needed. The result holds with 43 eyes of 24 mice if every calculated P must also be positive. Then 19 work with either.

**The limiting ratio is 1.053032234566, rounded.** In the one late DA10 comparison with rising b and falling P, the month-3 to month-6 b ratio is below 10/11. Thus the b increase cannot disappear within G = 1.10. The ratio of the earlier to later positive P gives the smallest later multiplier that can remove the opposite direction. At that exact ratio, using it in place of 1.054 above and favoring the first sequence wherever possible gives one tie. Every slightly larger limit permits strict agreement. The calculation uses exact fractions and checks for intervening sign changes. This threshold applies to this fitted model only.

## What the recording log could rule out

Even with **G = 1.10** and ties permitted, one common sequence fails in both short intervals. Assigning a sequence by strength alone fails at months 1–3. Assigning by cohort alone fails at months 3–6. Assigning by eye side fails in both intervals, and splitting further by cohort and side still fails at months 3–6. The calculation tests each individual ratio at every zero of a scaled difference, every intervening interval and both limits. Failure on one interval excludes every three-date solution for that grouping.

Allowing both cohort and strength to determine the sequence does work. In cohort A use no change for DA10 and (1, 0.996, 0.996) for log 1.4. In cohort B use the second sequence for DA10 and the first for log 1.4. This explanation allows different scales at two strengths in the same eye.

**For a Bristol review, establish which records actually shared a scale before fitting one.** A calibration tied to the same settings across the whole group imposes different constraints from a free assignment by mouse. The workbook does not establish those histories or trace quality. These calculations address directions, without requiring stable retinal function.

Run `python -B -S three_dates.py` to check the proposed ratios and totals. Add `--book PATH` for the [full direction and threshold check](three_dates.py) using the original S4 workbook. Calculated aggregates only. Source © The Author(s) 2021, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
