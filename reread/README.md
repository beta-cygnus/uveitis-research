# Which archived mouse images merit another look?

**Stop before fitting a prediction model.** In four of six tables there were no high histology grades left to find among complete mice below the day-27 cutoff. In the other two, the earlier grade selected more such mice on average, but a favorable choice among tied day-27 grades could match it. Only one mouse drove the sole strict advantage at a higher cutoff.

This is a [post hoc comparison](PLAN.md) of published grades. It measures how many selected mice had a high terminal tissue grade. There are no paired original and repeat readings to establish whether rereading images would correct a score. If the reviewer's sole aim is to find high tissue grades already linked to an archive, the direct histology records answer that question.

## Same number of review slots

One slot covers one mouse's bilateral images. For each measurement take the higher of the two eye grades. The higher side can change. This selection question differs from [comparing which eye graded higher](../side/README.md) and the original paper's bilateral averages.

Set aside mice already at or above the chosen day-27 fundus grade. Among the remaining **candidates**, select all who reached that grade on day 21. This sets the number of slots k using fundus grades alone. Compare the same k slots filled from the highest remaining day-27 grades downward. Count a hit when day-28 histology reaches the same numerical threshold in either eye. The analysis requires no assumption of equally spaced grades. The cutoffs are illustrative. A complete mouse has six recorded grades.

### Threshold ≥3

| Panel | Complete / total mice | High among candidates | Slots | Earlier rule hits | Day-27 hits, min to max | Day-27 mean |
|---|---:|---:|---:|---:|---:|---:|
| 2A | 48 / 54 | 0 / 27 | 1 | 0 | 0 | 0 |
| 2B | 21 / 21 | 0 / 13 | 1 | 0 | 0 | 0 |
| 3A | 17 / 22 | 0 / 6 | 1 | 0 | 0 | 0 |
| 4-1 | 18 / 21 | 0 / 8 | 0 | 0 | 0 | 0 |
| 4-2 | 37 / 41 | 4 / 23 | 6 | 4 | 2–4 | 8/3 |
| 4-3 | 26 / 30 | 2 / 12 | 2 | 2 | 0–2 | 4/5 |

In **4-2** the day-27 rule takes four grade-2 mice including two hits. It needs two of six grade-1 mice, two of whom are hits. Of the 15 possible choices, six yield two total hits, eight yield three and one yields four. In **4-3** it takes two of five tied mice. Three choices yield no hits, six yield one and one yields two. Means weight every tied subset equally. They are descriptive, without an assumption that an actual reviewer chooses randomly.

### Threshold 4 and missing grades

At grade 4, **4-2** has two high-grade cases among 27 candidates. In three slots, history picks one and day 27 picks none. Removing that one mouse erases the difference. None of the other five panels has a high-grade candidate at this cutoff. Only 2A would allocate extra slots among those five.

We also allowed every blank to take any recorded grade from 0 to 4. Both policies, eligibility, k and yields were recalculated **together** for each distinct feasible configuration. The table shows extra hits from history relative to the day-27 rule.

| Panel and threshold | Complete cases, all tie choices | Complete every blank, all tie choices | Complete every blank, uniform tie mean |
|---|---:|---:|---:|
| 4-2 ≥3 | 0 to 2 | 0 to 4 | 0 to 5/2 |
| 4-3 ≥3 | 0 to 2 | −1 to 3 | 1/2 to 2 |
| 4-2 ≥4 | 1 | −1 to 1 | 0 to 1 |

The ranges describe possible assignments, without estimating missing grades or the likelihood of each scenario. Some missing readings may never have been possible. In 2A only zero or one high-grade candidate is compatible with all 54 mice at either cutoff. The earlier rule captures none under every completion.

## Decision and limits

* Panel 2A has no positive examples among complete candidates for learning which to prioritize. Apparent perfect performance from predicting low throughout would be uninformative. The small groups that contain positives are already known and cannot serve as untouched validation. The analysis does not show that all predictive models must fail.
* Never pool panels. Among other matches, eight successive six-grade records align between 2A and 4-1, and another four between 2A, 3A and 4-2. Cross-panel mouse and experiment identities are unknown. No group label enters selection.
* [Dušek et al., §§2.4–2.5](https://www.mdpi.com/2073-4409/10/1/23) report a terminal histological grade. The [cited rubric, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4886056/) includes inflammatory and structural features. The data cannot identify which feature drove a high grade, or establish functional impairment, tissue progression or initial reader error.
* Reopen only if a separate archive has a genuine limited review budget and can assess whether masked rereading changes the interpretation. Fix the number of slots, handling of ties and definition of a useful correction before looking at outcomes.

## Reproduce

Run from here using Python 3.10+ and the standard library. The offline input is the checksum-locked [paired grade table](../side/pairs.csv), derived from [Dušek et al.](https://doi.org/10.3390/cells10010023), © 2020 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [source verification](../side/README.md) for grade extraction and attribution.

```sh
python -B reread.py
python -B test_reread.py
```

Both commands accept `--pairs PATH`. The first verifies [all comparisons](results.csv) and [stress results](stress.csv). Add `--write` to regenerate them. In results, `yield_frequency` lists each possible hit count followed by its number of tied subsets. For zero slots there is one empty selection. In stress, `complete_blanks` covers joint completions and `omit_one` removes each complete mouse in turn. The outer limits across ties and scenarios are `gain_min_lo` and `gain_max_hi`. Both checks recompute the budget for each scenario.
