# What can the missing eye-level OCT scores tell us?

**Two to four of the eight returning eyes must have had OCT score 2 on both days 13 and 18** if the printed daily counts apply to the [same eyes](README.md). The daily counts permit any overlap with the four eyes whose fundus grade fell. Adding the reported acuity ranks narrows that range, but one published cross-tabulation conflicts with this reconstruction.

[Stöcker’s grading definition, PDF p. 26](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=26) assigns score 2 both to severe changes and to a lost view. A persistent 2 could even represent different reasons on the two dates. Acuity is a behavioural measure with a floor. These data cannot identify persistent injury, independent visibility grades or an electrical response.

| Among the eight returning eyes | Daily counts and paired fundus/acuity data | Also requiring the reported OCT ranks |
|---|---:|---:|
| OCT 2 on both days | 2–4 | 4 |
| OCT 1 to 2 | 0–2 | 0 |
| OCT 2 to 1 | 2–4 | 2 |
| Persistent 2 among four fundus falls | 0–4 | 2 |
| Persistent 2 among three fundus falls with higher measured acuity | 0–3 | 1 |

## What the counts alone require

[Table 6, PDF p. 35](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=35) gives 14/16 eyes with score 2 at day 13 and 4/8 at day 18. Only two returning eyes at most could have started at score 1. Both visits have zero eyes at score 0. The accompanying prose says 12 eyes at day 13 but gives 87.5%, consistent with the printed 14. We use the table. With no OCT identifiers, every final score 2 could fall outside the four fundus declines or all four could coincide.

## Why the ranks matter

Use the [appendix, PDF pp. 78–84](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=78) and assume [Table 17, PDF p. 49](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=49) ranks these same 112 EAU eye-visits together, assigning tied values their mean rank. The 17 floor codes share rank 9. With 21 visits at OCT 2 and a reported mean rank of 11.19, the sum must lie between 234.885 and 235.095. Only **235** is a multiple of half a rank in that interval.

| Day | Number at OCT 2 | Lowest available acuities in cycles per degree | Minimum rank sum |
|---|---:|---|---:|
| 10 | 3 | Two floor codes and 0.122 | 36 |
| 13 | 14 | Thirteen floor codes and 0.306 | 141.5 |
| 18 | 4 | Two floor codes, 0.214 and one of two tied at 0.244 | 57.5 |

The three minima already sum to **235**. Choosing a higher rank on any date would exceed it. Both day-18 candidates at 0.244 had lower fundus grades and rose from the floor. Either choice gives the last column above. The [check](oct_counts.py) also finds feasible rank sums of 5,198 and 895 for OCT 0 and 1. It leaves the tie unresolved.

**Why this remains conditional.** [Table 5](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=33) and the appendix give 15 visits with fundus grade 0.5 or 1 and 25 with grade 2 or higher. [Table 10](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=41) gives 16 and 24. Both rank-compatible choices put **all 21** OCT 2 visits in the higher fundus group, whereas Table 10 puts **20** there. No assignment satisfies all these inputs. The last column explicitly sets Table 10 aside and preserves the original fundus grades. An eye-by-date OCT export with a separate reason for unreadable views would decide this directly.

Run `python -B -S oct_counts.py` for the aggregate bounds. With the companion appendix reader and its PDF dependency installed, `python -B oct_counts.py --pdf Stoecker.pdf` verifies the histograms and paired counts against the source. We read Tables 6 and 17 manually.
