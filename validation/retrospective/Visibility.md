# Could a clear-looking record substitute for a field assessment?

**Six of 21 eye records with four negative findings still had recorded angiographic leakage.** In [Misawa et al.'s human uveitis series](https://doi.org/10.1371/journal.pone.0281714), neither examination flagged vitreous opacity or cells in 40 eyes. The leakage field was positive in six, negative in 15 and missing in 19. Keep all three counts. The fraction with recorded leakage among assessed eyes is 6/21. If all 40 had been assessed, the full fraction could range from 6/40 to 25/40 under unrestricted missing outcomes.

This observation concerns disagreement between different measurements. Angiography, ophthalmoscopy and widefield OCT need not detect the same phenomenon. Leakage is not an independent visibility rating or a structural injury grade. A negative cell observation can coexist with leakage without either reading being wrong. These data cannot determine relative accuracy, inflammation resolution, progression or treatment response.

## A retrospective comparison within each eye record

Use the 132 rows of the [supplement](https://doi.org/10.1371/journal.pone.0281714.s001), one per eye, with widefield OCT and clinical opacity and cell flags in columns F–I. Keep column R, the binary leakage field, distinct from the other angiography fields. Compare the flags only where R is present. The paper reports 68 people. Its 132 eye identifiers cannot recover links between fellow eyes. We use eye counts and no independent-eye significance test. The workbook provides no dates to verify simultaneity. The three-doctor consensus also does not show independent masked field reads.

| Comparison among 80 recorded leakage outcomes | Cells recorded, leakage absent | Leakage recorded, cells absent | Discordant |
|---|---:|---:|---:|
| Widefield OCT | 10 | 15 | 25/80 |
| Ophthalmoscopy | 3 | 24 | 27/80 |
| At least one method records cells | 13 | 9 | 22/80 |

For widefield OCT, the positive totals differ by only five eyes (45 cell calls versus 50 leakage calls). Yet **25** records disagree. A statement about similar frequencies cannot establish agreement on individual eyes. Of the 88 eyes with no opacity flag, 51 have a recorded leakage outcome. For the rule using either cell call, seven of these 51 have cells alone and six have leakage alone. In the same 88, [37 cell calls disagree between methods](grades/README.md) regardless of angiography availability.

## The independent visibility requirement

In [STOP-Uveitis](https://doi.org/10.1186/s40942-020-00245-w), seven of 37 eyes lacked gradable paired angiograms. Retaining those seven in the denominator puts the full count that could have improved between 25 and 32. This trial supplies a masked clinical reading example. It gives no linkage to the 132 eye rows or the preclinical series.

For a Bristol archive, distinguish the absence of cells, the absence of an opacity flag and the ability to read a matched retinal field. Preserve fields that were initially unreadable, newly visible or lost at follow-up. Do not call injury new in a field with no comparable earlier view. This is an interpretation check on existing records.

## Reproduction

[Summary table](leakage.json) groups opacity status, two cell indicators (OCT first), then positive, negative and missing leakage counts. Run `python -B -S coverage.py` here. Add `--misawa PATH` for the [original workbook](https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0281714.s001&type=supplementary). This reuses the [reader](grades/detection.py) and verifies the source hash. The new cross-tabulation is exploratory. Derived group counts from [Misawa et al.](https://doi.org/10.1371/journal.pone.0281714) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

[Bound the number of earlier lesions hidden by missing views](visibility/README.md) · [Stress-test regional loss in a workshop table](regional/README.md)
