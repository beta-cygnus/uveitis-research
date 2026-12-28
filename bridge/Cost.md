# A fixed budget for original eye records

**First decide whether the purpose is to check a particular claim, to find every possible example, or to estimate a rate.** In the [six-mouse study](../source/README.md), just two visits check the sole forced example, M4 weeks 7 and 8. If every original score is trusted, a fixed list of 58 visits covers every potential interval. Estimating a rate requires keeping the full eligible roster and the missingness information. Use all the eye records directly if already available.

One visit here means one mouse at one week with both eyes. One candidate interval links two consecutive visits. An eye event means a fall in the vitreous grade and a rise in the structural grade of at least one category each in the **same eye**. An interval can contain zero, one or two such events. These are bounds on recorded changes. Visible injury can predate the first positive grade.

| Budget | Unrestricted, intervals covered | Most eye events missed | With all seven bilateral examples, intervals covered | Most eye events missed |
|---:|---:|---:|---:|---:|
| 2 | 1 | 49 | Infeasible | — |
| 14 | 12 | 38 | 8 | 42 |
| 24 | 21 | 29 | 18 | 32 |
| 36 | 32 | 18 | 30 | 20 |
| 48 | 42 | 8 | 42 | 8 |
| 58 | 50 | 0 | 50 | 0 |

Each entry minimizes the maximum number of omitted eye events compatible with the published sums. No missing event has an estimated probability. At 14 visits the unrestricted choice covers just two mice. Keeping all seven intervals where the **bilateral** totals change in both directions covers six mice and gives an eighth interval for free through reuse of consecutive visits. Only M4 weeks 7–8 forces a same-eye change. With just two visits the unrestricted rule chooses M2 weeks 2–3 instead, because both eyes could qualify. It need not yield a single event.

## Which constraint costs coverage?

The [264 schedules](cost.csv) include unrestricted budgets 0–72, the forced M4 interval from 2, at least one candidate interval per mouse from 12 and all seven bilateral examples from 14. Requiring the forced interval costs at most **one** extra possible omission, incurred only at budgets 2–11 and 21–22. At 12–20 visits there is no such cost. Spare visits need not be used. Inspecting any extra records is allowed. The [independent proof](proof/README.md) explains the two conflicting M4 maxima and checks every schedule.

Coverage counts all consecutive candidate pairs whose endpoints are present, even if one visit is used twice. A missing week never turns the surrounding dates into a pair. The [interval analysis](budget/README.md) counts distinct intervals. This analysis counts eyes within intervals, which can change the preferred schedule. Neither selects treatments, estimates a rate or supplies a reference diagnosis.

## When does the list stop being useful?

The [exact model](Possible.md) assumes that the observed grade caps, week labels, reported sums and final count hold. One possible [hidden category](adaptive/Stress.md) can increase the list to 65. Allow two uncertain nonterminal totals and it can reach [71 of 72](quality/README.md). With equal marginal visit costs, a fixed screen saves effort only if screening and verification cost less than the omitted reads. The [cost calculator](value/README.md) allows different costs by visit and side. When the archive is reliable but retrieval is expensive, [an adaptive order](adaptive/README.md) might reduce the list after seeing the first 39 visits. It has the same 58-visit worst case.

## Replay

From the project root run `python -B bridge/cost.py` and `python -B bridge/proof/replay.py` with Python 3.10 or later. The first enumerates useful subsets of visits per animal. For each, it takes the largest omitted-event count across complete compatible eye histories, then combines the local choices under the common budget. Ties prefer more intervals, then the forced interval, more mice, more bilateral examples, fewer visits and deterministic mask order. The second uses a separate path calculation and a closed-form bound. The last six columns in the CSV list the chosen week numbers separated by vertical bars.
