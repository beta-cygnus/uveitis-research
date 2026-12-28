# Can the fellow eye substitute for an earlier recording?

**The two comparisons selected different eyes.** In five rabbits with repeated recordings, the study loader's first two sessions yield one eye at least 20% below its fellow at follow-up, but **none of the ten** at least 20% below its own earlier amplitude at the chosen strength. Even the ratio to the fellow eye can fall by 20% when the measured amplitude in the index eye rises. These are recorded values with unresolved time and quality information. They are a control for the analysis method, without evidence about uveitis progression.

[Question fixed before reading amplitudes](https://github.com/beta-cygnus/uveitis-research/blob/b8f429454ae407e5dfec1067aa444353f59a32bb/repeat/PLAN.md) · [Independent workbook and article audit](Audit.md) · [All threshold counts](comparison.csv)

## The same four numbers answer three different questions

The affected pair has the following values at 3 cd·s/m², in µV. R and L are the workbook's right and left eye labels. Each row represents one bilateral measurement.

| Selected session | R | L | L/R |
|---|---:|---:|---:|
| First | 130.98 | 117.01 | 0.893 |
| Second | 181.81 | 127.11 | 0.699 |

For the left eye, its own amplitude rises about **8.6%**, its final measurement is **30.1% below** its fellow, and its ratio to the fellow falls about **21.7%**. The right eye increased more. These three comparisons answer different questions. The animal also has the largest final difference between eyes in peak timing and the largest change in peak timing of any eye. The deposit lacks source traces for adjudication. Keeping the observations makes the arithmetic visible. This does not certify the signal.

## Check a consequential discrepancy

The [published study](https://doi.org/10.1007/s10633-017-9582-1) describes a ten-day comparison. The [deposited loader](https://doi.org/10.6084/m9.figshare.4246982.v1) retains the first two eligible blocks. Workbook dates put those blocks **31–32 days apart**. Only blocks 2 and 3 match ten days. The status of this latter interval is unclear. Its labels do not establish an untreated comparison. Two animals' name numerals switch in the middle block against the ID column. One birth date also changes. We use the authors' key and selection as the primary arithmetic reproduction and do not silently reconcile these discrepancies. Separate evidence from the article favors that pair, as described in [the audit](Audit.md).

| Blocks and linkage | Eyes | Same-eye drop | Final shortfall | Ratio drop | Same-eye and final | Same-eye and ratio |
|---|---:|---:|---:|---:|---:|---:|
| 1–2, study ID | 10 | 0 | 1 | 1 | 0 | 0 |
| 1–2, name numeral | 10 | 0 | 1 | 1 | 0 | 0 |
| 1–2, omit conflicting animals | 6 | 0 | 1 | 1 | 0 | 0 |
| 2–3, study ID | 10 | 3 | 1 | 3 | 0 | 2 |
| 2–3, name numeral | 10 | 4 | 1 | 3 | 0 | 2 |
| 2–3, omit conflicting animals | 6 | 1 | 1 | 2 | 0 | 1 |

All thresholds here are the exploratory 20% rule. The last two blocks produce three temporal flags in two animals by ID, with zero overlap with the single final shortfall. Removing one animal at a time leaves 1–3 temporal flags in eight eyes. In the primary comparison the only relative flags vanish on removing the contributing animal. The repeated 11 strengths and alternate selections all use the same five animals.

**Sensitivity matters.** At 10% for blocks 1–2 by ID there are three temporal flags versus two final shortfalls, with only one in common. At 25%, the temporal and ratio flags are both zero, while one final shortfall remains. At other strengths patterns change sharply. At 1 and 10 cd·s/m², the temporal counts at 20% are two and zero. At 0.1, nine eyes including both eyes of four animals have lower measurements by that margin, with only two final shortfalls. Small and changing peaks can be particularly hard to interpret. The selected stimulus and time comparisons must be held fixed to make sense of amplitude changes. No threshold here was validated for declaring a loss.

## Practical consequence

For a retrospective lab review, ask first for the absolute amplitude in the original eye at each visit, its side, condition, timing and quality. Keep the other eye as context. A ratio cannot supply a missing earlier observation. If only a final comparison is available, label it as asymmetry. The separate [mouse controls](../outside-transfer/matched/README.md) concern side selection at one visit.

## Methods and replay

For amplitudes A (index) and B (fellow), let 0 and 1 index visits. The three ratios are A1/A0, A1/B1 and (A1/B1)/(A0/B0). Values ≤0.8 meet a 20% shortfall. Count each direction once. The zero-cutoff sensitivity uses strict decreases. Positive amplitudes permit cross-multiplication using integer hundredths of µV. An animal contributes two correlated eyes. We do not analyze phases as independent samples.

[Reduced file](pairs.csv) is a study-specific transformation of Michael Bach's [Figshare data, v1](https://figshare.com/articles/dataset/Test-retest_reliability_of_scotopic_full-field_electroretinograms_in_rabbits/4246982) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected 330 scotopic peaks, projected dates onto a common origin, replaced animal and label identifiers by their ranks, paired channels, and preserved peak times and amplitudes, including the third block for sensitivity. Peak amplitude times 100 and strength times 10,000 were within rounding tolerance of integers. Each of the 165 rows has two positive amplitudes, without duplicate measurement blocks at a given visit and strength. The underlying trials were already averaged. The derived tables do not contain trace-level quality decisions.

[Comparison rows](comparison.csv) cover three linkage rules, two adjacent comparisons, 11 strengths and five cutoffs. The key is `link,first_block,strength,cutoff`. Columns prefixed `n_` give the eight possible flag combinations in temporal, fellow and ratio order. `loo` gives the range after leaving out one animal, and `both` counts animals with both eyes flagged.

From the repository root, run the first two commands offline with Python 3.10+. The last two use the [original workbook](https://ndownloader.figshare.com/files/6925979) without executing the deposited scripts.

```text
python -B repeat/compare.py
python -B repeat/test_compare.py
python -B repeat/read.py allDataTestRetest.xlsx
python -B repeat/corroborate.py allDataTestRetest.xlsx
```
