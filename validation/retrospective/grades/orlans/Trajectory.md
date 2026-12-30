# What changes when the six-month visit is included?

**In 49 eyes from 27 mice, the b-wave and estimated peak both fell from month 1 to month 6 at both strengths. Four eyes from four different mice showed opposite directions over a shorter interval.** The direction depended on the strength. The single DA10 case had b rising and peak falling. Only the stronger flash had the pattern seen in the [two eyes of one Sourd primate](../sourd/README.md), with b falling and peak rising.

This exploratory extension follows the [earlier two-date comparison](README.md) in [Orlans et al.](https://doi.org/10.1038/s41467-021-25204-3), an inherited retinal degeneration study. Month 1 is already a follow-up. The mouse series is a check on interpretation. It provides no independent uveitis validation.

## Keep the same eyes and both strengths

[Supplementary Figure 4, PDF p. 6](https://pmc-oa-opendata.s3.amazonaws.com/PMC8368061.1/41467_2021_25204_MOESM1_ESM.pdf#page=6) labels S4a/b, c/d and e/f as months 1, 3 and 6. We used the [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC8368061.1/41467_2021_25204_MOESM4_ESM.xlsx) with the same animal code and eye role across visits. Row 11 is log strength 1, or **10 cd·s/m² (DA10)**. Row 12 is **log 1.4, approximately 25.1 cd·s/m²**. At each strength use positive trough magnitude A and b. The signed peak P = b − A assumes the b measurement starts at that same trough.

The table keeps identical eyes with positive A and b at all six combinations of date and strength. Each row totals 49. There were no ties.

| Strength | Months | Both down | Both up | b down, P up | b up, P down |
|---|---|---:|---:|---:|---:|
| DA10 | 1–3 | 47 | 2 | 0 | 0 |
| DA10 | 3–6 | 47 | 1 | 0 | 1 |
| DA10 | 1–6 | 49 | 0 | 0 | 0 |
| Log 1.4 | 1–3 | 44 | 3 | 2 | 0 |
| Log 1.4 | 3–6 | 47 | 1 | 1 | 0 |
| Log 1.4 | 1–6 | 49 | 0 | 0 | 0 |

Requiring **positive P as well** leaves 43 eyes from 24 mice and keeps all four opposite-direction cases. Eyes within animals, strengths within eyes and intervals sharing month 3 are dependent.

## What the inclusion rule changes

Two cohorts of 17 mice give 68 potential eyes. Among records with codes and a complete profile there were 64 eyes at month 1, 64 at month 3 and 60 at month 6. Of 56 eyes with codes at every date, 54 had positive A and b throughout DA10, and 51 throughout log 1.4. The intersection gives the 49 above. Empty profiles and filled columns without a mouse code stay unpaired.

Among named profiles, neither strength had exact zero A or b readings. All negative values were at month 6. DA10 had two negative A and one negative b. Log 1.4 had four negative A and one negative b. Their meaning is uncertain. We excluded those eye-strength pairs from any interval using that reading, without converting signs or replacing missing cells with zeros.

| Months | Named eye pairs | DA10 positive pairs (mice) | Log 1.4 positive pairs (mice) |
|---|---:|---:|---:|
| 1–3 | 62 | 62 (31) | 62 (31) |
| 3–6 | 58 | 55 (29) | 53 (28) |
| 1–6 | 56 | 54 (28) | 51 (27) |

Using all available positive pairs in each interval adds **no further opposite directions**. For example, one of 55 late DA10 pairs showed opposite directions. Even on the assumed 68-eye roster, 13 unqualified pairs could hide additional cases. The frequency in the full cohort is unknown.

## Could scale alone account for the disagreements?

The [study methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC8368061/#Sec22) describe averaging up to 16 measurements per dark level. The S4 tables do not give trace acceptance decisions, repeat amplitudes, or a check of each trough. Use the following as a sensitivity analysis only.

At unchanged scale, allowing each A and b to vary independently by ±0.5 µV at each date still forces three of the four disagreements. Now let a multiplier h between 10/11 and 11/10 rescale the later date, with the same h on A and b. The table gives the **smallest error allowance in µV per measured amplitude** that can remove every strict disagreement in the 49-eye set, rounded to six decimals. A tie suffices. Each interval is solved separately.

| Months | One multiplier | One per strength | One per cohort | One per animal |
|---|---:|---:|---:|---:|
| 1–3 | 0.692627 | 0.453684 | 0 | 0 |
| 3–6 | 0.244977 | 0 | 0.244977 | 0 |
| 1–6 | 0 | 0 | 0 | 0 |

At ±0.5 µV, a shared scale across both strengths leaves at least one early disagreement somewhere among the 98 eye-strength pairs. It need not be one of the original two. Allowing a different scale by strength changes that conclusion. A separate multiplier for each animal can remove all disagreements within either interval without extra error. These alternatives do not establish that scale changed. They do not fit a single three-date calibration. The [three-date analysis](ThreeDates.md) tests all three intervals together.

**Calculation.** With z = h/(1+h), let q = z b₁ − (1−z)b₀ and r = [z P₁ − (1−z)P₀]/2. An allowance e on each measured amplitude can move q or r by at most e. If their signs oppose, the smaller of |q| and |r| is the least allowance that can make at least one of them zero. A tie suffices even if the other value moves. Otherwise the required allowance is zero. For a shared multiplier take the maximum requirement over all eye-strength pairs in the group. It is piecewise linear in z. The script checks both endpoints and every crossing of the lines 0, ±q and ±r using rational arithmetic. Independent groups take the maximum of their separate minima. All minimizing allowances preserve positive A and b.

**Practical use.** A lab can check both adjacent intervals and the full interval on one fixed roster. Verify the flash label, waveform reference, accepted repeats and whether gain was shared before interpreting a discrepancy. No individual measurements are republished here.

Run `python -B -S trajectory.py` for the [aggregate checks](trajectory.py). Add `--book PATH --captions PATH` for the original workbook calculation and supplement fingerprint. The figure labels were read manually. Aggregates calculated from Orlans et al. © The Author(s) 2021, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
