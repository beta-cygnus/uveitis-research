# What can Ward’s repeated clinical averages establish?

**Even a rise in the later averages cannot tell us which eyes changed structurally.** Even if every eye returned, the archive would need the original within-eye component grades. The Bristol thesis already distinguishes resolved signs of activity from persistent scarring.

## Check the denominator first

[Ward, chapter 4, Fig. 4.4, printed p. 125](https://research-information.bris.ac.uk/ws/portalfiles/portal/297442143/Amy_Ward_Thesis_Final_Edits_.pdf#page=150) plots blinded clinical scores for recipient eyes in experimental autoimmune uveitis at days 0, 2, 7, 14, 21, 35 and 67. The caption reports means and SEMs for 8–78 eyes per time point. [Section 2.5.1 and Table 2.2](https://research-information.bris.ac.uk/ws/portalfiles/portal/297442143/Amy_Ward_Thesis_Final_Edits_.pdf#page=77) describe averaging the criteria scored. [Fig. 4.3](https://research-information.bris.ac.uk/ws/portalfiles/portal/297442143/Amy_Ward_Thesis_Final_Edits_.pdf#page=149) includes day 51 and explicitly uses examples from different eyes. Days 35 and 67 are adjacent on the **plot** only. Do not pass them to a consecutive-visit analysis on that evidence.

[Ward et al. Fig. 5a](https://doi.org/10.1093/discim/kyaf019) shows a visually matching curve. The [two-panel figure](https://pmc-oa-opendata.s3.amazonaws.com/PMC13213613.1/kyaf019f5.jpg) has a caption ending with 12 eyes per time point after describing panel b. [Multiple possible counts](lattice/README.md) reproduce all four plotted moments. Do not assume a common denominator across panels or count these displays as independent. With exactly 12 equally weighted eyes and four integer grades each, the mean lies on a 1/48 grid. The nearest value to the thesis day-35 marker differs by about 0.00992. That exceeds a 0.005 tolerance but fits 0.01. Different divisors or averaging readers can also alter the grid. This is a reason to verify scoring, not evidence of a reporting error.

## A conditional bound

The thesis vector graphic gives approximately **1.428 ± 0.203** at day 35 and **2.500 ± 0.290** at day 67. The caption alone provides no upper bound on the union of eligible eyes that forces even one return. Different samples could have those two sets of scores. The same numerical summaries could also arise with complete retention.

Allow ±0.01 on every plotted mean and SEM as a reading sensitivity. With the same equally weighted eyes and comparable score at both dates, the mean increased by at least 1.0525 points. As an eye can increase by at most five points on a 0–5 scale, at least **21.05%** must have increased numerically. The bound becomes **26.31%** on a verified common 0–4 visible scale. A code for loss of view is not visible injury.

Even partial retention can suffice for this narrow statement. Suppose the error bars are ordinary eye-level sample SEMs and at least 95% of each date’s eyes are shared. For a date with n eyes and k retained, their mean can differ from the full mean by at most

`SEM × sqrt((n−1)(n−k)/k)`.

This follows by bounding the between-subset sum of squares by the total. With n ≤ 78, the two possible shifts total at most (0.2025 + 0.290 + 0.02) × √(77/19). The shared eyes’ mean therefore rises by at least 0.0207. This is illustrative, without a measured retention rate. It does not apply to clustered or model-based error bars. Neither calculation identifies which component increased.

## A stronger counterexample for the reporting decision

Consider **invented** scores from 14 returning eyes, with all four domains 0–4 and complete. [Table 2.2](https://research-information.bris.ac.uk/ws/portalfiles/portal/297442143/Amy_Ward_Thesis_Final_Edits_.pdf#page=78) prints grades 1–5. Here we allow 0 for an unaffected domain, consistent with the graph starting at zero. The [stricter example](alt/README.md) makes no such assumption. The four-grade totals for six eyes stay at 3, 3, 4, 5, 8 and 13. The other eight totals begin at 4, 4, 4, 4, 5, 5, 7 and 11 and all end at 13. Divide each total by four. The resulting two means and two ordinary SEMs each lie within 0.001 of the plotted values. These are arithmetic examples, without a claim about the true roster, pairing or pathology.

* Give the six tied eyes structural grade 1 and the others six grades of 2 and two of 1. Keep every structural grade unchanged.
* Alternatively raise any number of the six tied eyes to grade 2 and lower the same number of the other grade-2 eyes to grade 1. Every total still splits into the specified structural grade and three valid grades, because the remainder is between 0 and 12.

These examples preserve **every paired total and both structural grade distributions**, yet zero through six of the six tied eyes can have a structural rise. Even recovering separate structural histograms would leave the decision unresolved. The useful archive check is whether each original component can be joined by eye and date, with comparable field coverage.

Run `python -B validation/ward/verify.py` from the repository root for the arithmetic. No patient or individual animal records are reconstructed. The transcribed form coordinates come from the thesis PDF, page 150, object `/Meta389`, with tick centres 46.926 and 94.926 for scores zero and one. Day 35 and 67 marker ordinates are 115.45 and 166.93 with whisker half-heights 9.72 and 13.92. The file checked had SHA-256 `068ae4c15e2a6a03916332505496c0c8a84eb5dc168742326cc5591464193e52`.
