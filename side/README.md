# Does the more affected eye also have the higher histology grade?

**In the first panel, 14 of 50 complete mice had unequal day-27 fundus grades. Eight of those 14 had tied day-28 histology grades. Six had higher histology on the same side and none on the opposite side.** Thus only six rows could test the side ordering. All six agree, yet their group-specific side counts alone rule out more disagreements than agreements.

This is a retrospective check of [Dušek et al., §§2.4–2.5 and Figs 2–4](https://www.mdpi.com/2073-4409/10/1/23). The paper reports averages of eye grades. Its supplementary workbook preserves right and left. We compare the **ordering** of the two eyes within each mouse, without equating the two 0–4 scales. Clinical and histological observations differ both in modality and time. No functional endpoint is present.

## All mice, including ties

C means the higher side agrees. D means it differs. Exchanging the two histology labels swaps C and D. Ties contribute zero to the net C − D. Missing means one or more of the four grades needed for that comparison was unavailable. Tie columns are mutually exclusive. The last column shows the attainable net count across **all** rows if each missing entry can take any integer grade from 0 to 4.

| Panel | Complete / total | Tied on both | Fundus tie only | Histology tie only | C | D | Net with blanks resolved |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2A | 50 / 54 | 34 | 2 | 8 | 6 | 0 | +4 to +8 |
| 2B | 21 / 21 | 13 | 2 | 4 | 2 | 0 | +2 |
| 3A | 17 / 22 | 10 | 0 | 3 | 3 | 1 | −1 to +5 |
| 4-1 | 18 / 21 | 8 | 0 | 5 | 5 | 0 | +2 to +8 |
| 4-2 | 37 / 41 | 24 | 1 | 7 | 5 | 0 | +3 to +7 |
| 4-3 | 27 / 30 | 16 | 2 | 5 | 4 | 0 | +2 to +6 |

For 2A the net is 6/50 = 0.12 per complete mouse. Among informative mice the same-side fraction ranges from 3/4 to 1 over all completions. These are exact logical limits, with no assignment to any missing entry. Results condition on accurate laterality. Swapping one endpoint in three of the six agreeing rows would erase the positive observed net. There is no estimate of actual label errors.

The informative 2A rows are **19, 21, 24, 38, 41, 49** in the [renumbered table](pairs.csv), four right-higher and two left-higher on both measures. Requiring ≥2 points of separation on both scales leaves only rows 21 and 49. On 48 mice with all six scores, the day-21 comparison gives 3 agreements and 1 disagreement. The day-27 comparison gives 6 and 0. These informative subsets differ. There is no independent test of timing.

## Could side frequencies alone explain the result?

The post hoc check in [margins.csv](margins.csv) preserves the counts of right-higher, left-higher and tied histology rows while moving those labels between mice. It holds the fundus labels fixed. Each distinct assignment is counted once.

* **Hold the six doubly asymmetric mice fixed.** Across the panel, one of 15 assignments agrees on all six. Preserving each of the two source groups separately leaves only three assignments. One yields 6 agreements, two yield 4 agreements and 2 disagreements. A positive net is guaranteed by these restricted margins. The corresponding day-21 reference among the four informative rows reaches the observed net in one of two assignments. In panels 2B and 3A, the day-27 informative net is identical under every within-group reassignment.
* **Allow ties to move among all 50 complete mice.** Within groups, 53,970 of 1,105,104,000 assignments reach a net of at least six. Ignoring side altogether, the fraction with at least six mice asymmetric on both measures is 45/46,046. These checks ask whether asymmetry occurs in the same animals as well as which side is higher. They cannot establish that the side predicts tissue status independently of severity.

These are descriptive combinatorial fractions. The worksheet does not establish exchangeability, common severity, independent readings across modalities or the experiment of origin of each mouse. Panel 2A combines experiments. Published tables may reuse observations, so never pool the panels. Preserve side linkage where comparisons depend on it. These records cannot establish interchangeability of the eyes, validate a vitreous score or show structural progression.

## Reproduce

From this folder, Python 3.10+ and the standard library suffice. No network access is required.

```sh
python -B side.py
python -B test_side.py
python -B side.py --source PATH_TO_PUBLIC_SUPPLEMENT.zip
```

The first command checks [results](results.csv), [missingness bounds](bounds.csv) and [finite distributions](margins.csv) from the included grades. The last optionally verifies the exact ZIP and workbook digests, side and visit headers, masked group boundaries and derived grades. Add `--write` only to regenerate the CSVs. [Plan and post hoc additions](PLAN.md).

[Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC7823395.1/cells-10-00023-s001.zip) © 2020 Dušek et al., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), adapted from [Cells 10, 23](https://doi.org/10.3390/cells10010023). We retained six numerical score columns, recoded groups as a/b within panel and replaced N, N/A and dashes with blanks. Row numbers restart at one per panel and are never matched across panels. Source ranges in `cells-916613-supplementary_dataset.xlsx` are DATA-Fig2 rows 3–56 and 60–80, DATA-Fig3 rows 3–24, DATA-Fig4 rows 3–23, 24–64 and 65–94. RR, LL, RL and LR in results list the higher fundus side first. In gap-2 rows a tie includes any gap below two.
