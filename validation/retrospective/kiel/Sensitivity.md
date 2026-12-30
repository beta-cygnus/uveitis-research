# How fragile is the OCT overlap?

**No specific linkage between the three improving eyes and persistent OCT score 2 is established.** The [daily counts](OCT.md) alone permit any number from zero to three. Pooling the published ranks would force exactly one under a conditional model. A small shift in those grouped ranks could change that answer. The conflict between the source tables makes the range the appropriate lead result.

## What the calculation assumes

Keep the eight returning eyes and their printed fundus and behavioural results. Call an eye a member of the three if its fundus grade fell and acuity rose from the floor between days 13 and 18. Use the author's [Table 6](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=35) counts for OCT score 2. As in the [rank analysis](OCT.md), the conditional scenarios set aside Table 10 and treat all 112 EAU acuities as tied midranks wherever codes coincide. The alternative rank sums are sensitivity scenarios, with no claim that the paper used them.

Enumerate all choices for score 2 on days 13 and 18, 14 of 16 and 4 of 8 respectively. The 120 × 70 choices preserve the true correspondence of the eight returning eyes for the behavioural measurements. The 3 of 24 day-10 assignments can be minimized separately since changing those labels cannot affect late persistence. This reduces 17,001,600 possible assignments to 8,400 late combinations and one day-10 minimum. No missing identities are assigned as observations.

## Minimum pooled rank sum at each possible overlap

| Count of the three with OCT 2 twice | Lowest possible rank sum for all 21 OCT 2 visits | Mean rank at that minimum |
|---:|---:|---:|
| 0 | 239 | 11.38 |
| 1 | 235 | 11.19 |
| 2 | 236.5 | 11.26 |
| 3 | 249.5 | 11.88 |

With the minimum 235 allowed by [Table 17](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=49), exactly one of the three has a persistent 2 in the model. Allow the total to increase by 1.5 ranks and two become possible. Allow four additional ranks and zero becomes possible. Ordinary rounding of the printed mean cannot account for these shifts. Keeping OCT 0 fixed at rank sum 5,198 requires a compensating change in the OCT 1 mean, from 47.11 to 47.03 or 46.89 respectively. These are alternative summaries, never a simultaneous fit to all original tables.

## What if the prose count was intended?

Using 12 instead of 14 at day 13 permits zero to four persistent 2s even in all eight returning eyes. The new total is 19 and conflicts with Table 17's 21. Even transferring both counts to day 10 to retain 21, a hypothetical reassignment, gives a minimum rank sum of 256. The report cannot be reconciled by that substitution. No source value has been corrected.

The [conference abstract, item 425, printed S175](https://pmc.ncbi.nlm.nih.gov/articles/PMC7444158/pdf/#page=133) describes improved visual function as scores fell. The dissertation supports the emergence of measurable contrast in some eyes. None of the four late grade falls had numeric contrast at both dates, so their within-eye change in that threshold cannot be measured. The two reports appear to overlap. We make no assumption that the analyses used identical visits.

Run `python -B -S sensitivity.py` here. The [checker](sensitivity.py) uses only [aggregate counts](oct_counts.py). A persistent 2 can reflect an unreadable view. These calculations cannot adjudicate a structural lesion, retinal physiology or the reason for testing failure.
