# A retinal finding during reported inflammatory control

**A reason to keep the retinal review.** [Fischer et al., Figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6335700/figure/Fig3/) describe one mare's **left** eye. The authors date development of retinal degeneration to the interval between the 30- and 98-day examinations. At 98 days they describe continuing inflammatory control and unchanged subjective vision relative to the pre-index visit. A record of control alone would miss a reason to read that eye's fundus report.

This is a treated equine clinical example. A negative Leptospira c-value in the caption does not establish a sterile cause. Infection status varied in the cohort. The study cannot attribute the retinal change to a specific cause.

## What is paired?

| Figure 3 occasion | Recorded in the same left eye | Limit |
|---|---|---|
| Earlier episode, b1–c | 4/4 anterior flare with subsequent control | The 4/4 grade belongs to an earlier episode. |
| Index occasion, d | Acute recurrence. The Results report no signs of retinal degeneration before the index event in the three affected eyes. | The authors also report no detectable **pre-index flare** in those three. Clinical activity and a measured flare score are different. |
| Day 30 | Earlier boundary supplied in caption f | No separate activity reading, field-quality rating or matching retinal image shown. |
| Day 98, e–f | Control reported since the index event. The fundus finding is a focal area of tapetal hyperreflectivity. | Subjective vision is compared with pre-index status, not day 30. |
| Days 270 and 385, g–h | Control and a static lesion reported at both visits | These panels are external photographs. Panel f is the only fundus photograph. |

Thus the paper supports a clinical transition from recurrence to control with a newly **reported** finding by day 98. Within days 30–98 the caption suggests ongoing control. It supplies no measured drop in vitreous grade. The figure cannot separate incident injury from changes in visibility or detection. The clinical vision category also incorporates visible abnormalities. There is no matching electrical series or independently masked field comparison. The [three direct tests](../../PLAN.md) remain open.

[Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6335700/figure/Fig1/) describes a different left eye with folds already present and later resolution of flare. [Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6335700/figure/Fig2/) concerns a right eye. The posterior view was initially unavailable. Cataract maturation is described by day 113, with no active inflammation identified at days 60 and 113. These observations cannot supply Figure 3's missing views. The authors caution that mature cataracts could mask retinal findings.

## How many eyes had both findings at study level?

One eye per horse was analyzed, selected randomly when both qualified (29 bilateral cases). [Results and Tables 2–4](https://link.springer.com/article/10.1186/s12917-018-1722-7) give 86 eyes initially, 59 followed at least 30 days, 52 with control assessed independently of complications and three with recorded degeneration. **Final control and degeneration can overlap in zero to three eyes from those totals alone.** The 42 unchanged subjective assessments among 59 have no published crosswalk. Do not convert a report of no obvious deficit into an unchanged electrical response or count the illustrated case as an extra eye.

A conditional check shows why the distinction between a dated statement and final status matters.

- Assuming nested sets and a fixed final classification, the five-month subset contains 27 controlled eyes among 34. This leaves 25 controlled among all 25 shorter records. If the Discussion's example of a longer cutoff means five months and one degeneration case was excluded then, at least one of the three had final control.
- If Figure 3 also represents an analyzed eye with control at its **final** visit, it adds another such eye because its follow-up reached 385 days. Combined, those assumptions give 2–3. Neither the final-visit crosswalk nor all the assumptions are verified.

**The duration summaries challenge simple nesting.** The five- and seven-month rows would imply that ten omitted records averaged 243.8 days, above the seven-month group's minimum of 213. Even allowing ±0.5 day per published mean gives 240.9–246.7 days. Also, the 59-eye group would have a smaller sum of squared durations than the 43-eye subset under either sample or population SD, even allowing ±0.5 day on means and SDs. A common fixed duration per eye cannot explain all rows as printed. Keep the overlap calculation conditional.

Run `python -B -S check.py` to enumerate counts and verify both duration checks. Optional `--xml PATH` checks [followup.csv](followup.csv) against [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6335700/fullTextXML). The script checks aggregate arithmetic. The timeline is a reading of the published figures and text.

Adapted Table 2 counts and durations with abbreviated headings from B. M. Fischer, R. J. McMullen Jr, S. Reese and W. Brehm, [BMC Veterinary Research 15, 29 (2019)](https://doi.org/10.1186/s12917-018-1722-7), © The Author(s) 2019, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
