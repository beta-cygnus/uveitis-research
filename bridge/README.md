# What can a lab leave out of a retrospective review?

**If complete, side-specific grades already exist, analyze every eligible row.** The problem here is different. Suppose a lab has only bilateral scores immediately available, while retrieving the original eye records takes time. A narrow question is whether the same eye's vitreous grade fell while its structural grade rose. Which visits have to be retrieved to check every possible instance of that recorded change?

[Why a Bristol lab might care](Bristol.md) · [What the scales mean](Domains.md) · [Rounding and denominators](Denominators.md) · [Analysis choices](PLAN.md)

## Choose a review objective

| What the reviewer needs | Lowest justified workload in this example |
|---|---|
| Check a single forced counterexample | Inspect M4 weeks 7 and 8, both eyes, using the original fields. The labels alone cannot establish visibility. |
| Cover every possible event from exact bilateral component scores | [Request 58 of the 72 mouse-weeks](Possible.md). This preserves both endpoints of every possible event and saves 14 visits (19.4%) over full retrieval. |
| Start with a smaller order and request more if necessary | [Read 39, then zero to 19 more](adaptive/README.md). The best case requires particular eye allocations. Budget for all 58. |
| Only 14 mouse-weeks are available | [Retrieve the endpoints of the seven bilateral examples](budget/README.md). Reusing adjacent visits covers eight possible windows and includes all six mice. A list maximizing coverage alone can omit four mice. |

One visit here means a mouse and a week with both eyes available. We count visits assuming equal cost and reuse of images. A window is two adjacent visits. An eye event is one eye meeting both change criteria. Counts of windows and eye events can differ.

**These are workload bounds, without a validation claim.** Every number comes from the same [six Auckland mice](../theses/README.md). The grading scale, maximum recorded structural grade of 3 and terminal count of six eyes at 3 are study-specific. Reliable sums are assumed. Do not remove images on this basis if a grade may be missing, a visibility change would alter the score, or the goal is an unbiased cohort estimate. For the latter, retain the roster and assess all eligible outcomes, including ungradable and missing visits.

## Why checking only a stable or improving total fails

[Bradley et al.](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2021.630022/full#T1) already illustrate that similar summaries can mask different pathology. We ask how much a selection rule could omit in a longitudinal example. Here F is a sum of four Auckland fundus components, T the published sum of all six, V the vitreous grade and S the fundus structural grade. All are bilateral. No numerical conversion to Bristol grades is made.

| Rule for selecting intervals | Windows | Distinct visits | Of 7 bilateral examples included | Possible same-eye events missed |
|---|---:|---:|---:|---:|
| F falls or ties | 15 | 27 | 0 | 1–40 |
| F without S falls or ties | 19 | 32 | 1 | 1–35 |
| T falls | 12 | 23 | 1 | 1–41 |
| T falls or ties | 17 | 33 | 3 | 1–36 |
| V falls | 23 | 44 | 7 | 0–31 |
| V falls or S rises | 41 | 60 | 7 | 0–14 |
| V falls and S rises | 7 | 14 | 7 | 0–43 |
| Same-eye event is possible | 50 | 58 | 7 | 0 |
| Every interval | 66 | 72 | 7 | 0 |

This table credits only the selected comparisons even when retrieved images could support more. [The budget calculation](budget/README.md) counts all adjacent pairs that can be formed after retrieval. Including T ties adds two [recorded examples](Ties.md). Either could come from changes in opposite eyes. All four rules in the top section miss the one forced event. The remaining columns are compatibility limits across complete eye histories, without probabilities. Additional bounds in [screen.csv](screen.csv) optimize the omitted fraction using a common history for numerator and denominator.

## The assumption that saves the most work

If we **forbid opposing movements** between eyes in either V or S at every interval, the candidate list collapses to the seven bilateral examples (14 visits). This would be a substantial saving, but the premise is unverified. In [an independent anterior grading example](../flip/README.md), opposite changes occur while the bilateral sum stays level. This separate observation cannot calibrate vitreous change here. Dropping the terminal constraint and allowing S up to 4 expands the list to 51 windows and 60 visits. Requiring changes of at least two in V and S yields 25 windows and 38 visits. That is a different question and no individual event is then forced.

## How to check it

[The main calculation](screen.py) builds every permissible visit state for V and S, checks whether it can connect to both endpoints of the entire series, then propagates attainable pairs of event counts and omitted counts. Each transition uses a single eye allocation at a shared visit. [An independent argument](Possible.md) finds a simultaneous witness for every candidate, as well as another history with just one event. Repeated measures in six animals cannot establish an incidence.

[Complete selection table](screen.csv) · [Individual windows](eligibility.csv) · [Leave-one-mouse and caption checks](exclusions.csv) · [Tie examples](Ties.md) · [Independent retrieval proof](adaptive/README.md) · [Fixed eye-event budgets](Cost.md) · [Cost and break-even calculator](value/README.md) · [Unknown under-read](adaptive/Stress.md) · [Uncertain sums](quality/README.md)

The main setting is `primary`. The `coherent` settings disallow opposite movements. The `two` settings change both target thresholds and the V/S rules to two points, leaving a fall of a combined score defined as any decline. In the omission table `caption` removes the three intervals touching disputed M6 weeks 5–6. Exclusions are bilateral only. `possible_pairs` counts distinct attainable (total, omitted) count pairs. Fraction bounds use only positive totals. A zero minimum total means no event is also possible.

Run from the root with the Python standard library.

```text
python -B bridge/screen.py
python -B bridge/tie_check.py
python -B bridge/possible.py
python -B bridge/budget/budget.py
python -B bridge/adaptive/certificate.py
python -B bridge/adaptive/stress.py
python -B bridge/quality/quality.py
python -B bridge/cost.py
python -B bridge/proof/replay.py
```
