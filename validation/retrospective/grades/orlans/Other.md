# What survives if eye labels are incomplete?

In the [main comparison](README.md), at least **30 of 34 mice** have one or more eyes with lower DA10 b, lower estimated peak P and a thinner mean photoreceptor layer under the guarded reading. At least **14** have this combination in both eyes. These are conditional lower bounds. The tables do not identify which animals had all three changes.

This readback uses [Orlans et al. (2021)](https://doi.org/10.1038/s41467-021-25204-3), [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC8368061.1/41467_2021_25204_MOESM4_ESM.xlsx) and [supplement pp. 5–6](https://pmc-oa-opendata.s3.amazonaws.com/PMC8368061.1/41467_2021_25204_MOESM1_ESM.pdf#page=5). © The Author(s) 2021, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We calculated new aggregate bounds across months 1 and 3. Month 1 is already a follow-up.

## The roster assumption comes first

Assume 17 distinct animals per cohort, the same animals at both visits in both modalities, consistent side labels, and one slot per eye in each stratum. The distinct header codes across S4a/c/e and S4b/d/f number 17 in each set, with no overlap. This supports separate rosters but cannot verify the unlabelled OCT columns. A named empty slot supplies no observation. The month 6 sheets contribute to the header check only.

Compare b and P = b − a with a taken as positive depth in S4 row 11, conditional on a shared trough. Compare eight-site means from S3a/g and S3b/h, allowing any permutation of eyes between visits and modalities. The guarded calculation treats each column containing a zero as unknown and allows ±0.5 µm at each other site.

| Handling of electrical labels | OCT reading | Eyes out of 68 | Mice with at least one eye out of 34 | Mice with both eyes out of 34 |
|---|---|---:|---:|---:|
| **Explicit matched codes** | Printed | 56 | 31 | 22 |
| **Explicit matched codes** | Guarded | 48 | 30 | 14 |
| Also count anonymous completions | Printed | 60 | 33 | 26 |
| Also count anonymous completions | Guarded | 52 | 32 | 18 |
| Ignore all longitudinal codes | Printed | 44 | 28 | 10 |
| Ignore all longitudinal codes | Guarded | 36 | 27 | 2 |

Every entry is a lower bound. For each cohort and side with at least d joint electrical falls and t thinner columns, at least max(0, d + t − 17) eyes meet both conditions. With resulting right and left bounds R and L, at least max(R,L) animals have one or more such eyes, and at least max(0, R + L − 17) have both. Add across disjoint cohorts. This counts animals without assuming independence of fellow eyes.

## What changes when anonymous measurements count?

**Exploratory only.** Assume each filled anonymous slot is a different roster member from the other slots at that visit and that corresponding a and b columns represent the same eye. Preserve the labelled pairs first. In each stratum there is exactly one remaining measured month 3 pair. Both numbers are below every available candidate from month 1. No identity or cross-date column ordering needs to be assigned.

| Stratum | Unmatched month 1 candidates | Month 1 minima, b and P (µV) | Remaining month 3 pair, b and P (µV) |
|---|---:|---:|---:|
| A right | 2 | 540.90, 424.225 | 338.23, 288.538 |
| A left | 2 | 504.10, 397.696 | 313.14, 257.590 |
| B right | 1 | 495.62, 403.786 | 234.56, 204.376 |
| B left | 1 | 518.39, 418.292 | 359.50, 302.448 |

The four additional declines give 64 of 66 observed eye comparisons in this sensitivity analysis. The two empty month 3 eye slots remain unknown. As a separate challenge, discard all longitudinal codes while retaining within-visit wave pairing and distinct roster slots. Maximum bipartite matching finds the largest number of pairs that could avoid a strict fall in both quantities. Subtract from 17 in each stratum. At least 9, 13, 11 and 15 joint electrical declines remain in table order.

## Zeros and summary checks

In cohort A the calculated averages agree with Fig 6a to rounding for all 34 month 1 and 33 of 34 month 3 columns. S3g L3:L10 averages 5.25 µm, or 8.4 excluding zeros, while Fig 6a L5 gives 9.88. Substituting the Fig 6a averages still gives 16 and 17 as the minimum right and left thinning counts. A zero in S3g AE enters a matching average of 14.375 µm, displayed as 14.38. At month 2 S3d column L likewise matches Fig 6a at 6.5 when both zeros are included. That sheet has only ten populated columns per side. A number entering an average does not establish whether it meant a physical zero or a missing measurement.

Run `python -B -S other.py` to check the bound arithmetic from frozen counts. Add `--book SOURCE.xlsx --captions SUPPLEMENT.pdf` to verify both SHA-256 digests and independently read the workbook with [the checker](other.py). Caption interpretation is visual. No inferred identity, waveform quality claim or inflammatory endpoint is supplied by this comparison.
