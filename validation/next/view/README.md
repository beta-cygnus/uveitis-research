# When an optical count is low, what was visible?

**Archive decision.** Keep a field-specific readability entry even for visits with a numerical cell count. A low count can coexist with a high count by another method in the same compartment. If the posterior view is lost, retain that visit in the denominator and leave unseen cells and layers unknown. Neither example provides an adjustment factor for mouse vitreous counts.

## Rabbit anterior chamber · two observations dominate the discrepancy

[Edmond et al. 2016](https://doi.org/10.1167/iovs.15-18883) compared anterior chamber SD-OCT with aqueous cell density in 62 observations from 12 eyes of six rabbits, four to six observations per eye. Both methods report cells/µL. Define the signed difference as aqueous minus OCT. [Table 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC4968924.1/i1552-5783-57-9-OCT184-t02.jpg) gives means of 132.9 and 56.0, a gap of 76.9. Two isolated high-aqueous, low-OCT points in [Figure 2A](https://pmc-oa-opendata.s3.amazonaws.com/PMC4968924.1/i1552-5783-57-9-OCT184-f02.jpg) can account for **over 70% of the net difference**. Their eye identities and dates are unknown. They could come from a single rabbit.

| Net chart tolerance per axis | Share from two points | Remaining 60 mean difference | Mean at CCT ≥470 µm, conditional | Mean below 470 µm, conditional |
|---|---:|---:|---:|---:|
| ±4 pixels | 72.7–76.7% | 18.5–21.7 | ≥132.0 | ≤66.3 |
| ±8 pixels | 70.4–77.6% | 17.8–23.6 | ≥116.3 | ≤69.4 |

Conservative rounding. All mean differences are in cells/µL. These are sensitivity bounds on the displayed observations. They carry no sampling interpretation. The two-point share uses the **signed** total, allowing cancellation. We retain all observations in the primary summary.

**Conditional split.** [Results and discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC4968924/) describe the high-aqueous outliers as having central corneal thickness (CCT) ≥470 µm. Only the last two columns require the two selected points to be among those ten observations. Figure 2B shows the other 52 with a shorter horizontal axis, so disappearance from B alone would not prove membership. [Table 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC4968924.1/i1552-5783-57-9-OCT184-t01.jpg) lists only five haze observations. At least five of the ten thick-cornea observations therefore fall outside the haze tally, with no individual assignments.

The calculation uses nonnegativity. Two points bound the aqueous total in the ten from below. Five distinct high OCT markers in B bound the OCT total in the 52 from below. Subtract each lower bound from the corresponding all-session upper total to bound the opposite subset. No other dots need to be resolved. We allow ±0.05 for one-decimal table entries. Native centres and axis calibration are in [check.py](check.py). The tolerances cover combined reading and axis error, roughly a half and a whole marker, chosen after inspection. These are outer bounds.

[Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC4968924/#i1552-5783-57-9-OCT184-f01) illustrates signal loss with depth. The reported rank correlation rose from 0.53 to 0.65 after restriction. More intense inflammation, partial sampling of the chamber and differences in cell distribution could also change the gap. Conditioning on CCT changes the sample. The figures do not establish the effect of improving visibility within an eye.

## African green monkey · what the score leaves out

[Corey et al. 2022, Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9404367/#fig4) link B205's right eye from baseline to day 2. Pupil diameter fell from 8 to 5 mm as the summed clinical score rose from 0 to 8.75. **Neither number establishes whether a retinal field was readable.** [Figure 6 and results](https://pmc.ncbi.nlm.nih.gov/articles/PMC9404367/#fig6) describe a group and some mild retinal changes. They do not assign those changes to B205. The authors describe loss of visible vitreous cells and impaired layer segmentation in poor views. [Supplement S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC9404367.1/tvst-11-8-17_s001.docx) specifies a limited-view annotation for obstruction by corneal opacity, fibrin or lens opacity. It supplies rules, with no per-eye values.

[Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9404367/#tbl3) reports exact agreement on 1,764/1,939 parameter comparisons (91.0%) and 24/94 examination totals (25.5%). The nominal 94 × 21 parameters exceed the listed comparisons by 35. We found no basis to assign those slots to lost views. Neither agreement fraction measures reproducibility of a same-field change across dates.

## Replay

Run `python -B -S check.py`. Optional `--source DIR` checks hashes of the original rabbit Table 1, Table 2 and Figure 2 JPEGs plus the primate S1 DOCX linked above. The script checks our arithmetic and source identity, leaving chart reading to inspection. The authors' files are [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Only our analytical note and calculations are included. These studies inform [Q2](../../PLAN.md) without establishing a longitudinal replication.
