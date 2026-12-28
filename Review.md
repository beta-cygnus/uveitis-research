# Did a stable fundus total hide a higher structural grade?

Extract the kit, read the [two-page note](Review.pdf), open [Validation.html](Validation.html) locally and choose **Lab report**. Start with the fictional example. It covers 16 eyes from eight mice on days 7 and 14. Each row below narrows the previous one.

| What can be checked? | Eyes | Mice |
|---|---:|---:|
| Unchanged, unrounded four-component total | 9 | 6 |
| Same full grading field clear twice | 6 | 4 |
| Higher structural grade | 5 | 4 |
| Two independent masked readers also see a rise | 4 | 3 |
| Lower vitreous grade | 3 | 3 |
| Comparable, accepted electroretinograms (ERGs) at both visits | 1 | 1 |

**Only one of the three eyes had interpretable paired ERGs.** It met the illustrative 20% decline threshold. Function remains unresolved in the other two. A non-recordable response has no numerical amplitude. Keep it separate from measured zero, poor signal and missing records.

## Would the report change?

Choose one sentence in an existing report. Use the [review form](Review-plan.md) to fix two consecutive visits and the full eligible roster. One confirmed exception could change “no structural grades rose” to “one eye had a higher structural grade despite an unchanged total.” It leaves the group mean intact. A newly visible finding cannot establish when injury occurred.

Try **Local animal CSV files** with the [fictional roster, scores and views](window/fictional/). Use days 7 and 14, one grade in each direction and 20% for ERG. Omit the ERG file, enter `NONE` for the endpoint and choose **Check local files**. The four corroborated rises among unchanged totals should remain. The three that also have a vitreous fall now lack comparable ERGs. Expand **Was the ERG measured or non-recordable?** to see 16 missing rows per date. The separate panel that includes every total direction shows 0 of 4 interpretable pairs. With an ERG file, visit totals include every endpoint code. For a specific endpoint, use the paired comparison.

For a review, copy the [blank templates](window/blank/). Use one ERG template. The optional `erg-with-status.csv` adds `recordability` and supports an explicitly non-recordable response with blank amplitude. Save the selected template as `erg.csv`. The [column guide](Columns.md) explains the complete input rules. Use only authorised, coded animal records. **No patient records.** Keep files and results local.

[Public evidence and limits](https://github.com/beta-cygnus/uveitis-research/blob/main/validation/README.md) · [Independent count check](https://github.com/beta-cygnus/uveitis-research/blob/main/window/Independent.md)
