# How many candidate windows fit a fixed archive budget?

**Reading 58 of 72 mouse-weeks covers all 50 candidate windows.** On the same records, selecting visits whenever either bilateral vitreous grade fell or structural grade rose uses 60 mouse-weeks and covers 43 candidates. The screen saves two reads and closes seven gaps even after crediting the broader rule for reused visits. This exploratory comparison assumes existing, accurate bilateral component grades. It measures archive coverage only.

## Counting a read

One read covers both eyes of one mouse at one archived week. A window is one pair of consecutive weeks for that mouse. Reading weeks 4, 5 and 6 covers 4→5 and 5→6. There is no extra charge for comparisons, and gaps are never bridged. We count a window once even when both eyes qualify. The list is chosen before reading sides. Each read has equal cost. No acquisition schedule, diagnostic accuracy or biological effect is evaluated.

The [primary screen](../Possible.md) uses the six [Shome et al. mice](https://doi.org/10.3390/biomedicines11072022) at weeks 1–12. A candidate admits a vitreous decrease and a structural increase of at least one grade in the same eye. The model permits opposing changes between eyes and enforces the recorded structural cap and terminal count. A single admissible history can contain events in **all 50** candidates. A different one contains only the forced M4 weeks 7–8 example. Consequently the worst possible number of distinct positive windows left unchecked is exactly 50 minus candidate coverage. This is a bound, with no probability attached.

| Budget in mouse-weeks | Maximum covered | Smallest worst-case missed | Mice represented at maximum | Maximum if all six represented | Maximum retaining all seven bilateral examples |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 14 | 12 | 38 | 2 | 8 | 8 |
| 24 | 21 | 29 | 3 | 18 | 18 |
| 36 | 32 | 18 | 4 | 30 | 30 |
| 48 | 42 | 8 | 5–6 | 42 | 42 |
| 58 | 50 | 0 | 6 | 50 | 50 |

A mouse is represented when at least one of its candidate windows is covered. The last two columns impose separate constraints. All seven recorded bilateral cochanges together happen to represent all six mice.

**A counterexample to maximizing counts alone.** At 14 reads, taking weeks 2–8 from M2 and M5 covers 12 candidates and misses the only forced example. Replacing M5 with M4 keeps coverage at 12 and includes that example. Alternatively, reading the endpoints of the seven bilateral cochanges covers eight candidates across all six mice. M4 weeks 8→9 are already available between the two selected windows 7→8 and 9→10. This attains the all-mice maximum at that budget. Retaining the forced example alone costs no coverage at any budget shown. If the sole objective is checking its records, two reads suffice.

## Exact lower bound and independent enumeration

The [eligible starts](../eligibility.csv) form eight disjoint runs of lengths 10, 10, 8, 8, 6, 5, 2 and 1. For a target of k ≥ 1 candidate windows, find the smallest number j of longest runs whose combined length reaches k. At least j separate runs are needed. Within a run, r selected windows require at least r + 1 visits. Thus the minimum is k + j, achieved by taking consecutive windows and stopping partway through the last run if needed. Zero windows require zero visits. Covering at least 25, 40, 45 or 49 candidates therefore costs at least 28, 45, 51 or 56 reads respectively.

The [checker](budget.py) independently enumerates all 4,096 visit subsets for each mouse and combines maxima by cost, representation and required windows. It compares the unconstrained answer against the formula at every budget. In [the complete table](budget.csv), blanks mean infeasible. Each constrained maximum is optimized separately.

From the project root run `python -B bridge/possible.py` to verify the simultaneous-history premise, then `python -B bridge/budget/budget.py` to verify the table. Use `--write` on the second command to regenerate the CSV.
