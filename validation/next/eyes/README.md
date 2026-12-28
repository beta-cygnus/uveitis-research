# A paired increase can still be hard to rank

[Gutowski et al. (2017)](https://doi.org/10.1167/iovs.16-20824) supply a real eye key. Their [Table, p. 1525](https://iovs.arvojournals.org/arvo/content_public/journal/iovs/936100/i1552-5783-58-3-1521.pdf#page=5) links four EAU mice across days 15 and 21. The Results identify right eyes at days 0, 15 and 21. Only days 15 and 21 have EAU rows in the table. [Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC5361579/figure/i1552-5783-58-3-1521-f04/) is selective. Panels A–I and K illustrate one eye, while J shows two animals with inflammation. The table preserves the other two.

[Detection sensitivity](Detection.md) · [One influential scan](Evidence.md) · [Related records](Followup.md)

**Archive decision.** Keep a separate flag for vitreous consolidation even when a numeric OCT count is present. An export of counts alone would hide the reason one comparison is uncertain.

| Right eye | Mean vitreous count per OCT B-scan, day 15 → 21 | Recorded change | Consolidation | Day 21 histology inflammation grade |
|---|---:|---:|---|---:|
| EAU 1 | 38 → 47 | +9 | Absent → present | 1 |
| EAU 2 | 4 → 62 | +58 | Absent → absent | 0.5 |
| EAU 3 | Both entries printed as 0/0 | Unresolved | Absent → absent | 0 |
| EAU 4 | Both entries printed as 0/0 | Unresolved | Absent → absent | 0 |

The larger printed increase and larger day-21 OCT count are in the eye with the **lower** terminal grade. The ordering at day 15 is the reverse. The reported terminal histology vitreous counts, 178 versus 56 for eyes 1 and 2, follow the grade ordering. They are ancillary. The Methods explicitly describe histologic cell counting for the other models and the 0–4 inflammatory grade for EAU. OCT and histology counts have different sampling units.

The authors describe **consolidation as an area grade when individual vitreous cells cannot be counted**. The table reports both a number and a positive mark for EAU 1 on day 21. Their joint interpretation across scans is unresolved. The flag is neither a retinal injury score nor an independent rating of field visibility. Excluding that eye as a sensitivity leaves only one complete, numerically interpretable pair. The two-eye ranking then disappears. Neither comparison can validate a surrogate or measure the size or direction of a visibility effect.

## Preserve ambiguous entries

| Treatment of table notation | Excluded for consolidation | Unresolved pairs | Increases | Ties | Decreases |
|---|---:|---:|---:|---:|---:|
| Keep printed numbers | 0 | 2 | 2 | 0 | 0 |
| Exclude positive consolidation | 1 | 2 | 1 | 0 | 0 |
| Hypothetically read 0/0 as zero | 0 | 0 | 2 | 2 | 0 |
| Both sensitivities | 1 | 0 | 1 | 2 | 0 |

The narrative reports two animals without evidence of inflammation on day 21. It does not define the slash notation. The first two analyses leave it unresolved. No day-0 value is inferred. The bioluminescence column is omitted. For example, the first EAU day-21 flux is 2.95 × 10⁴ in the table and 2.85 × 10⁴ in the prose. No flux value or image resemblance is needed to establish the table key.

**What remains unknown.** The authors report day-21 outer retinal disruption including folds in the same two animals with day-15 inflammation. No separate retinal injury grade is provided at both times. Corneal thickening and visible vitritis are described, without a comparable field-visibility grade and independent masked assessments. No ERG is reported. These data demonstrate repeat linkage and a reason to audit selection. They leave [Q1–Q3](../../PLAN.md) unresolved.

## Replay and credit

Run `python -B -S eyes.py` here. Add `--table PATH` to check the local copy of the [original table JPEG](https://pmc-oa-opendata.s3.amazonaws.com/PMC5361579.1/i1552-5783-58-3-1521-t01.jpg) by SHA-256. This verifies source version, not automatic transcription. The script joins [observations.csv](observations.csv) on printed animal, stated side and day. It checks four denominators, the paired changes and terminal ordering, without using row order.

[Source](https://pmc.ncbi.nlm.nih.gov/articles/PMC5361579/), M. B. Gutowski, L. Wilson, R. N. Van Gelder and K. L. Pepple, *Invest. Ophthalmol. Vis. Sci.* 58, 1521–1528 (2017), © The Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The CSV adapts only the eight EAU rows. Animal labels omit spaces. Side is from the text. Consolidation signs are encoded as absent or present, `slash_zero` preserves the unresolved literal 0/0, and blank histology fields represent unavailable values.
