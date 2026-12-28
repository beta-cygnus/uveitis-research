# Does absence of anterior reactivation rule out two posterior findings?

**Nine of 40 eyes without recorded anterior uveitis reactivation during months 3–12 had both subretinal fibrosis and subnormal full-field electroretinography (ffERG) at month 12.** This is a new cross-tabulation of a published table for Vogt–Koyanagi–Harada disease. It tests whether the recorded anterior history alone rules out the combination. It cannot show when fibrosis appeared, whether posterior inflammation subsided or whether amplitude fell.

## How to check the count

Use Ruy F. B. G. Missaka's [2023 University of São Paulo thesis](https://teses.usp.br/teses/disponiveis/5/5149/tde-15022024-152817/pt-br.html), [Appendix 9.3, printed pp. 101–103](https://teses.usp.br/teses/disponiveis/5/5149/tde-15022024-152817/publico/RuyFelippeBritoGoncalvesMissaka.pdf). Read across each eye row marked OD or OE. Count a primary event only when all three conditions hold on that row.

* Column **b**, anterior reactivation during months 3–12, is coded 2 for no.
* Column **c**, month-12 fundus findings, contains code 1 for fibrosis. The combined entry `1,2` includes fibrosis. Code 2 alone is sunset glow fundus.
* Column **a**, month-12 ffERG, is coded 2 for subnormal. Code 1 is normal. NA is unavailable.

| Anterior reactivation | Fibrosis | Normal ffERG | Subnormal ffERG | Unavailable | Total eyes |
|---|---|---:|---:|---:|---:|
| No | No | 12 | 19 | 0 | 31 |
| No | Yes | 0 | **9** | 0 | 9 |
| Yes | No | 3 | 9 | 3 | 15 |
| Yes | Yes | 0 | 10 | 1 | 11 |

All four unavailable ffERG entries occur in the reactivation group. Its joint count is 10 recorded and at most 11 of 26 under either completion of the missing result with fibrosis. The primary numerator stays at nine. A subnormal result required at least one parameter below the fifth percentile of matched controls. The table supplies no continuous change from baseline. See thesis pp. 33–35 and Tables 6 and 8.

**Transcription limits.** The public PDF's indexed table text was available. Direct PDF access timed out. Two parses of the same indexed text, anchored at the side and independently counted from the last column, gave the same totals. Five rows contained an extra blank before the side marker. Omitting all five leaves 9/38 among eyes without recorded reactivation. This is a formatting sensitivity. A separate recount of each side and an independent extraction across the indexed table rows agreed on all 12 combined cells. A visual check against the original typeset table remains desirable. The code checks arithmetic on aggregate inputs and cannot detect every transcription error.

**Cross-checks.** The 66 side-marked rows, 33 per side, agree with Tables 6 and 8 on 26 reactivations, 20 fibrosis findings, 15 normal and 47 subnormal recordings. [Missaka et al. 2025, pp. 2–4 and Table 1](https://doi.org/10.1186/s40942-025-00673-6) confirms the counts of fibrosis, assessed ERGs (62) and subnormal ERGs. The paper matches the institution, dates, ethics reference and sample size of the thesis. Treat these as the same study. The paper describes month-12 fundus photographs and **64** eyes with month-12 OCT. Neither number supplies eye-specific visibility or recording quality, or proves examinations occurred on the same day.

## Why two eyes matter

Restricting to one fixed side gives **5/20 right eyes and 4/20 left eyes**. Each side counts distinct people. Some people can contribute to both sides. For privacy we retain only side-specific margins. Across all bilateral pairings of those margins, 5–9 people would have at least one eye meeting all three conditions, among 20–33 with at least one eye without recorded reactivation. The possible person-level fraction ranges from 5/33 to 9/20. Requiring *both* eyes free of reactivation would permit anything from 0% to 100% with the retained summaries. These bounds describe lost linkage, not sampling uncertainty. We make no independent-eye significance claim.

The same São Paulo service contributed to [Souto et al. 2026, Methods](https://doi.org/10.1007/s10633-025-10080-9). The thesis covers June 2011–March 2021 and the 48-month study covers June 2011–December 2021. Authors overlap. Participant overlap is unknown. Do not pool the reports, treat them as independent replication or use the month-12 result to verify a month-48 estimate.

**Decision for an archive review.** Retain eyes without recorded anterior recurrence when checking structural and functional findings. The result concerns a specific historical cohort. A test of same-eye change still needs repeated compartment-specific inflammatory grades, comparable structural views and qualified amplitude measurements. See the separate [serial amplitude check](Serial.md) and [recording checks](Qualification.md).

Run `python -B check.py` and `python -B test_check.py` from this folder with Python 3.10 or later. The [scope note](PLAN.md) records which questions followed inspection of the tables. The scripts are offline and retain no participant rows.
