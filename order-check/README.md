# Does the JAX publication document the same recordings?

**For thousands of eye pairs, the two archives agree on the mouse, day and both amplitudes. Count them once.** [Wotton et al. 2025](https://doi.org/10.1371/journal.pgen.1011886), Methods and [S2 Fig](https://doi.org/10.1371/journal.pgen.1011886.s002), describe right-before-left dark-adapted recordings and alternating sides in light-adapted recordings. Side and order could therefore coincide in the dark-adapted data. The observation cannot distinguish physiology, acquisition order, selection or other sources of asymmetry. No individual order timestamps were verified.

## Record check

Compare the [published analysis workbooks](https://zenodo.org/records/16944276) with four [JAX_ERG_003](https://web.mousephenotype.org/impress/ProcedureInfo?action=list&pipeID=12&procID=1383) IMPC b-wave exports. Workbook mouse and animal IDs coincide. Require literal equality with the external sample ID, the same calendar day, one specimen and one session for the two explicit sides. Age and sex agree in every match. Compare amplitudes only after linking, as parsed numbers without fitting or rounding.

| Condition | Published mice | IMPC pairs | Shared ID | Same day | Both amplitudes agree | Also agree if swapped |
|---|---:|---:|---:|---:|---:|---:|
| Scotopic | 4,160 | 4,741 | 3,767 | 3,767 | 3,767 | 3 ties |
| Photopic | 4,069 | 5,301 | 3,692 | 3,690 | 3,690 | 0 |

Two photopic IDs have equal amplitudes across sources but workbook dates two days later. Exclude both links. Unlinked rows could still overlap. In the complete published sheets the right side is lower in 2,500/4,160 and 1,946/4,069 respectively. The [paper's quality review](https://doi.org/10.1371/journal.pgen.1011886.s004) considered metadata, signal quality and variability. All included rows have complete status and blank side-specific blindness fields. Neither certifies individual trace quality. Comment fields are populated on 1,398 and 1,413 rows respectively and were not interpreted.

## What transfers beyond the publication dates?

Apply the original holdout rule. Start with 5,321 mice with a left photopic entry and omit all 726 nominated cases and candidate controls. Of 4,595 others, each condition requires its own positive bilateral pair. Below, counts include ties in denominators. Ratios are medians of individual right/left amplitudes.

| Condition | 11 Jun 2019 to 26 Jan 2022, right lower | Ratio | Linked subset within that period | Later through 21 Jul 2026, right lower | Ratio |
|---|---:|---:|---:|---:|---:|
| Scotopic | 2,199/3,687 | 0.930 | 1,924/3,260 | 197/361 | 0.973 |
| Photopic | 1,756/3,687 | 1.016 | 1,501/3,183 | 459/891 | 0.988 |

The earlier 3,687 have both conditions. Among the 348 later with both, the right side is lower in 190 scotopic and 194 photopic. Dropping the left photopic entry requirement adds 40 later scotopic pairs and changes 197/361 to 215/401, median 0.992. The directional contrast weakens in later records. Coverage, mice per date and availability of both responses change too. This retrospective split uses the workbook end date. It cannot establish a time trend or a correction factor.

## Reproduce

Run `python -B order.py` for aggregate count checks. For a full read-only replay run `python -B order.py --impc IMPC_DIRECTORY --paper WORKBOOK_DIRECTORY` with Python 3.10+ and the standard library. Supply the matched-study `matches.json`, IMPC `reserved-{004,007,010,012}.json` exports and unmodified `Scotopic_ready_for_analysis.xlsx` and `Photopic_ready_for_analysis.xlsx`. The script pins workbook SHA-256 values and compares 26 aggregate rows. Source workbooks by Wotton and White, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and [IMPC](https://www.mousephenotype.org/) are credited for these secondary summaries. No row data or notes are redistributed.
