# When does checking the sums cost more than the screen saves?

The [58-visit screen](../Possible.md) assumes exact recorded totals. If **two unknown cells** could each be wrong by one point, a fixed list that covers every possibility needs **71 of 72 visits**. Even one visit's worth of extra checking would erase that saving. These are hypothetical errors, with no estimate of their frequency.

## Fixed list before seeing the original records

Use [Shome et al.](https://www.mdpi.com/2227-9059/11/7/2022), Appendix A, Figures A2d and A3a, and the nominated [projection](../../components/projection.csv). A window is two adjacent weeks within weeks 1–12 in one mouse. Keep both visits if one eye could have a fall in vitreous grade V and a rise in structural grade S, each by at least one category. Reuse shared visits.

| Uncertainty allowed across the entire archive | Candidate windows of 66 | Visits of 72 | Visits avoided |
|---|---:|---:|---:|
| Exact recorded sums | 50 | 58 | 14 |
| One S sum may need +1 | 55 | 63 | 9 |
| One S sum may need ±1 | 56 | 65 | 7 |
| One V or S sum may need ±1 | 57 | 65 | 7 |
| Two V or S sums may each need ±1 | 65 | 71 | 1 |
| Three V or S sums may each need ±1 | 66 | 72 | 0 |
| Separate target, one possible hidden structural category U | 55 | 65 | 7 |

**Sum uncertainty.** A cell is one bilateral component total in one mouse-week. Allow up to the stated number of distinct cells in weeks 1–11 to change by one. Hold all week-12 totals fixed. Keep recorded eye grades in V 0–4 and S 0–3, with six eyes at S = 3 at week 12 per §3.1.4. This leaves M6 with terminal S grades 1 and 2 in either order. Use V and S alone, without constraints from other plotted totals. Possible corrections need no visibility assumption. This stress test allows hypothetical errors beyond the [documented alternative readings of the plots](../../source/PROVENANCE.md).

The [replay](quality.py) enumerates allowed splits and both sides at each window. Each compatible window can extend to a complete history by preserving all other sums and choosing a compatible terminal roster. There are no restrictions on opposing movements. Take the union over possible error locations before retrieval. Different windows can require incompatible corrections, so the table does not count simultaneous events. M5 weeks 1–2 alone remain excluded at two edits. With V totals 0→5 and S 0→0, the window needs two V corrections and a later S correction.

## Why 63 and 65 are both possible

* A +1 correction to one recorded S total adds five windows. These start at M1 week 4, M3 weeks 2 and 3, and M6 weeks 2 and 3. Permitting −1 as well adds M4 weeks 11–12, where both recorded S totals are 6. Lowering the earlier total to 5 permits a same-eye rise. This adds two visits.
* The [separate visibility analysis](../adaptive/Stress.md) keeps **all recorded sums exact**. Its target uses S + U up to 4. At most one eye-visit, including week 12, can have U = 1 and only if its V is at least 2. Only a later correction can create a new rise. M4 weeks 11–12 can qualify through a later hidden grade. M6 weeks 3–4 cannot, since V totals 2→2 preclude a falling eye ending at 2 or above. Relative to the +1 sum scenario this loses a window whose endpoints were already covered and adds two visits. The fixed list again needs 65, now across 55 windows. Retrieving recorded grades cannot reveal U.

## When to stop

With equal incremental retrieval cost c per bilateral visit, list length n and extra screening or verification cost H, require **H < (72 − n) × c** for a net saving. Count only costs that differ between strategies. Use actual omitted costs for unequal visits. No times were measured.

If visibility is unknown but complete scores are exact, the recorded arithmetic still applies. A missing flag cannot establish comparable fields. If grade availability, denominators or side linkage are uncertain, keep affected records and both adjacent comparisons unresolved. Never treat an ungradable eye as zero or bridge a missing visit. Stop exclusions when uncertainty cannot be bounded, the aim is a visibility or biological audit, or grades are already available cheaply. Keep the full roster for cohort estimates.

Ophthalmology already uses sensitivity analyses for missing reference grades in [Australian retinal screening](https://doi.org/10.1038/s41598-021-94178-5) and ungradable results in the [EyeArt submission](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223357.pdf#page=9). Those comparisons concern accuracy under missing information. Here the output is a fixed retrieval list size.

Run `python -B bridge/quality/quality.py` from the project root with Python 3.9+ and the standard library. An optional positional path overrides the input. The script checks each row above and prints additional candidate starts.
