# Would the same eye tell a different story?

**Keep the original follow-up and check visibility independently.** In one human uveitis archive, substituting the fellow eye at baseline for a later affected-eye measurement reverses the direction in 7 of 35 paired records. In another, clinicians and widefield OCT disagree about cells in 37 of 88 eye records even when neither assessment flags opacity. A third study documents how many pairs were lost to ungradable imaging.

These are three independent checks on assumptions. They cannot be joined. They leave [the preclinical questions](../../PLAN.md) open. No series here follows independently graded inflammation and retinal injury together with masked field visibility in an animal.

## 1. Preserve the later measurement

[Ahn et al.](https://doi.org/10.1371/journal.pone.0180109) studied unilateral HLA-B27-associated anterior uveitis. In the [S1 workbook](https://doi.org/10.1371/journal.pone.0180109.s008), each row gives baseline inflammation grade, affected-eye and fellow-eye subfoveal choroidal thickness, their difference and, where available, the later affected-eye thickness. The study describes one affected eye per participant. The link rests on these named columns in a single record. No second table, assumed row order or invented left/right label is needed.

Of 50 consecutive candidates, three were excluded for media opacity obscuring choroidal layers, two for high myopia and one for other ocular disease. All 44 included rows had a baseline grade of 1+ to 4+. The authors describe repeat imaging after control to 0.5+ or less, 1–4 weeks later. The workbook gives 35 paired rows. The paper reports 35 participants followed for at least one month. The 1–4 weeks refer to the imaging interval. Exact follow-up grades and dates are absent from the workbook.

| Affected-eye thickness, 35 paired records | Result |
|---|---:|
| Mean before → after | 262.5 → 239.5 µm |
| Mean and median change | −23 and −13 µm |
| Thinner / unchanged / thicker | 29 / 1 / 5 |
| Substitute fellow baseline, same nonzero direction / opposite / tie | 27 / 7 / 1 |
| Median absolute discrepancy between changes | 19 µm |

For affected baseline B, fellow baseline C and affected follow-up E, compare E−B with C−B. Opposite directions require a strictly negative product. The absolute discrepancy is |E−C|. This substitution is our [counterfactual check](Plan.md). The published investigators used the actual follow-up. A baseline fellow eye can be a useful anatomical comparison without supplying a missing later measurement.

**Robustness and limits.** Two complete rows share all five values. With no participant key, equality of values cannot justify deleting one. Collapsing identical profiles as a sensitivity check leaves seven opposite directions in 34 rows. In a post hoc check requiring both changes to exceed 5 or 10 µm in magnitude, five or three of the original 35 pairs still point in opposite directions. These cutoffs have no assumed clinical meaning. With nine unavailable measurements, the number thicker among the 44 could range from 5 to 14 if all had comparable follow-up. There is no observed group without an inflammation decrease at the selected endpoint.

The workbook reproduces both baseline group summaries, all 44 between-eye differences, both reported correlations and the paired Results values. The abstract instead gives 262.1 ± 66.5 µm for the earlier paired value. [Supplementary Table 3](https://doi.org/10.1371/journal.pone.0180109.s007) gives the full-sample baseline of 266.6 ± 73.4 µm. Preserve the paired denominator. Two investigators checked segmentation, correcting errors by consensus. The sheet lacks independently masked field-visibility grades. Anterior inflammation and choroidal thickness cannot establish vitreous activity or retinal injury.

## 2. Absence of an opacity flag does not certify a view

[Misawa et al.](https://doi.org/10.1371/journal.pone.0281714) compared widefield OCT with ophthalmoscopy in posterior uveitis and panuveitis. The [S1 file](https://doi.org/10.1371/journal.pone.0281714.s001) places each eye's two cell findings and two vitreous opacity findings in the same row. The study describes three-doctor consensus. The recorded signs do not measure how much of a shared field was visible.

| Eye records | Eyes | Cell detection differs | OCT alone | Ophthalmoscopy alone |
|---|---:|---:|---:|---:|
| Neither flags opacity | 88 | 37 | 26 | 11 |
| Either or both flag opacity | 44 | 21 | 18 | 3 |
| All | 132 | 58 | 44 | 14 |

The opacity calls themselves disagree in 38 eyes. Coding 1 as presence reproduces [Table 1](https://doi.org/10.1371/journal.pone.0281714.t001) for each finding. Report cell directions explicitly. For example, 28 of 42 clinical cell-positive eyes and 46 of 90 clinical cell-negative eyes agree by OCT. The corresponding percentages appear in reverse order under the sensitivity and specificity headings in [Table 3](https://doi.org/10.1371/journal.pone.0281714.t003). No reference standard is assumed here.

These are [within-row comparisons](DetectionPlan.md) in 132 eyes from 68 people, with neither independent patient observations nor a verified interval. Angiography findings were populated in 80 rows. Keep 52 missing findings separate from negatives. The test cannot distinguish field coverage, timing, resolution or reader effects. An absence of opacity gives no assurance that the same cells or regions were assessed.

## 3. Keep ungradable comparisons in the denominator

[Sadiq et al., STOP-Uveitis](https://doi.org/10.1186/s40942-020-00245-w) required gradable fluorescein angiography at baseline and month six. Two independent certified readers scored images masked to time and treatment. A senior reader resolved discrepancies. Seven of 37 study eyes lacked a gradable pair. Among the 30 usable pairs, 25 inflammation scores improved, three worsened and two were unchanged. If every missing pair could have been assessed, the full-cohort count improving would lie between 25 and 32 of 37. This is a missing-outcome range, without imputing individual outcomes.

Use the pooled results only. [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7539516/#Tab4) labels both subgroups as 15, while the counts total 16 and 14. The pooled line reconciles with the text. The report does not resolve which date or field was lost in each of the seven eyes, give reader-level gradability histories or link those eyes to separate retinal injury ratings.

## What to check in Bristol

For one sentence that could change, start with the original roster. Identify whether each later value is an observation of the same eye. Keep substitutes and missing visits separate. Require an independent judgment of comparable fields before calling a structural finding new. Where only a disease score or opacity flag exists, keep visibility unknown. These checks concern reporting and do not estimate a treatment effect.

## Reproduce

Use Python 3.10+ without extra packages. From this directory run `python -B -S ahn.py` and `python -B -S detection.py` for consistency checks on [Ahn](ahn.json) and [Misawa and STOP](detection.json) aggregates. To replay the original records, download the unchanged [Ahn XLSX](https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0180109.s008&type=supplementary), [Misawa XLSX](https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0281714.s001&type=supplementary) and [STOP XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC7539516.1/PMC7539516.1.xml) locally, then use

```sh
python -B -S ahn.py --book /path/to/ahn.xlsx
python -B -S detection.py --book /path/to/misawa.xlsx --stop /path/to/stop.xml
```

The scripts check source digests, verify the study summaries and retain no individual records. The linked [Ahn et al.](https://doi.org/10.1371/journal.pone.0180109), [Misawa et al.](https://doi.org/10.1371/journal.pone.0281714) and [Sadiq et al.](https://doi.org/10.1186/s40942-020-00245-w) materials are used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes comprise aggregate summaries, within-record comparisons and missing-outcome bounds.

[Oxford grading references](Oxford.md) · [Named primate example](NHP.md) · [Bounds when attendance is unclear](../nhpcheck/README.md)
