# How much could the choice of comparison side matter?

**In a retrospective six-mouse scenario, 26.2% of all-right assignments met the same rule as 6.1% of all-left assignments.** The balanced fraction was 12.1%. This is a warning about an analysis convention. None of these percentages estimates disease incidence, treatment response, the frequency of false positives or the impact of optical clarity.

## The question

Consider a report highlighting a group in which **at least three of six** index eyes have a b-wave amplitude at least 20% below the fellow eye. This is a deliberately illustrative rule. What happens if only the assignment of the index eye changes? No eye receives an intervention here. The scenario was chosen after inspecting the [reserved comparisons](Holdout.md).

We use measured responses. Each trial selects a recording date uniformly among dates with at least six available pairs, then selects six different animals uniformly on that date. Each contributes one comparison. All-right always uses the right eye as index. Balanced assigns exactly three right and three left without using any amplitude to decide which. All-left always uses the left. Every scenario uses the same recorded pairs. We calculate the distribution exactly.

| Condition and pool | Dates | Eligible mice | All right | Balanced | All left |
|---|---:|---:|---:|---:|---:|
| Dark, all available | 257 | 3,630 | 26.15% | 12.05% | 6.08% |
| Light, all available | 322 | 4,265 | 11.82% | 11.46% | 13.86% |
| Dark, both conditions required | 254 | 3,611 | 26.46% | 12.13% | 6.15% |
| Light, both conditions required | 254 | 3,611 | 13.73% | 13.12% | 15.95% |

The dark contrast is **20.08 percentage points** between fixed sides. Selection matters twice. Requiring both ERGs changes which animals enter. Requiring six pairs on the same date favors earlier recording dates. Of 257 eligible dark dates, 247 fall in 2019–23 and supply 3,566 of 3,630 mice. The 2025–26 subset has just seven eligible dates, 46 mice and probabilities of 0%, 2.86% and 14.29% respectively. One date generates the entire all-left result there. Neither the aggregate pattern nor its apparent reversal is a reliable rule for another period.

For a site with existing paired measurements, keep the actual side, order and recording date. Report fixed-side sensitivity only if that comparison is meaningful. If one eye alone had disease or an exposure, relabeling it cannot change the history. Use stratification and show whether a side-specific reference would change the interpretation. Never select a reference eye after inspecting its response.

## Exact calculation

On one date, let `n` be the number of available mouse pairs. Of these, `r` pass with right as index and `l` pass with left as index. Positive measurements and a positive shortfall make these categories disjoint. For sample size `m` and `k` right assignments, the assignment count is `C(n,k) C(n−k,m−k)`.

Enumerate how many of the `k` right slots use each of the three categories, weighted by the product of the three combination counts. For each such selection, choose the remaining `m−k` left slots from the animals still available, distinguishing those that pass on the left from the rest. Divide each resulting hit count by the total assignment count. Average distributions equally across eligible dates. Computations use integer counts and rational probabilities, rounded at export.

[Scenario table](scenarios.csv) includes group sizes four, six and eight, shortfalls of 10%, 20% and 30%, two condition pools and calendar subsets. The output omits settings with no eligible recording date. Each row gives the probability for at least half and the full count distribution. One case per mouse is counted. Outcomes can share a date or litter across alternative scenarios. Do not interpret the number of possible assignments as a sample size.

[Direct enumeration](scenario.py), [an independent assignment calculation](../side-check/six.py) and a [third check using inclusion–exclusion](../validation/six_dates.py) agree on the six-mouse dark comparison. The second also verifies the common and light pools. Run from the project root.

```text
python -B -S control/scenario.py
python -B -S control/test_scenario.py
python -B -S validation/six_dates.py control/mice.csv
```
