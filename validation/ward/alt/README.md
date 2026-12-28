# Does the Ward counterexample need a zero grade?

Run `python -B -S validation/ward/alt/demo.py` from the project root. [This replay](demo.py) passes each invented configuration through the [local lab report](../../../window/README.md). The fictional visits are days 1 and 2. The published days are not assumed consecutive. All five runs preserve four tied totals, with zero to four recorded rises. Fields, masked readings, vitreous scores and recordings are absent. No independent confirmation or functional conclusion follows.

**No.** An alternative arithmetic construction uses only grades 1–4 in all four domains of [Ward’s Table 2.2](https://research-information.bris.ac.uk/ws/portalfiles/portal/297442143/Amy_Ward_Thesis_Final_Edits_.pdf#page=78). It preserves every paired total and the structural-grade histogram at both dates. These are invented numbers, with no inference about which anatomical combinations occur or how many eyes returned.

| Constructed group | Count | Earlier total | Later totals | Initial structural grade |
|---|---:|---:|---|---:|
| Unchanged total | 4 | 5 | 5, 5, 5, 5 | 1 |
| Exchange group | 4 | 5 | 12, 13, 13, 13 | 2 |
| Other | 3 | 4 | 5, 7, 12 | 1 |
| Other | 2 | 6 | 15, 15 | 3 |
| Other | 1 | 16 | 15 | 4 |

First keep every structural grade unchanged. Then swap the later structural grades of any equal number of eyes from the first two groups. **Zero through four of the four unchanged totals can hide a structural rise.** At each date the structural counts for grades 1 to 4 remain 7, 4, 2 and 1. Every remainder is an attainable sum of three grades in 1–4.

The constructed totals sum to 80 and 140, with squared sums 576 and 1,644. Dividing by four and using ordinary eye-level SEM gives 1.42857 ± 0.20203 and 2.50000 ± 0.28947. All four quantities are within 0.001 of the two plotted means and error bars in [Fig. 4.4, days 35 and 67](https://research-information.bris.ac.uk/ws/portalfiles/portal/297442143/Amy_Ward_Thesis_Final_Edits_.pdf#page=150). The 14-eye count is a construction. The two labels do not establish consecutive visits.

Run `python -B verify.py` to enumerate all 256 within-eye grade combinations and check each exchange count against the transcribed vector coordinates.
