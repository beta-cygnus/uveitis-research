# Could the same eye look worse because the view improved?

**A single missed grade can erase the only forced same-eye example.** Across the full set of six mice, there is even a possible history in which nine one-grade under-readings make all seven apparent structural rises during vitreous declines consistent with unchanged structure in both eyes. A different compatible history needs no under-reading. There is no way to estimate the true contribution of visibility from these scores alone.

This is an exploratory reanalysis of [Shome et al.](https://doi.org/10.3390/biomedicines11072022) under their [grading rules and the reconstructed paths](../source/README.md). The seven marked intervals are mouse-weeks, from 23 weeks with a drop in the bilateral vitreous total. The 66 intervals share six animals. A grade is an ordinal category. Moving one category in this model does not specify an area of injury. Neither image quality nor retinal function is observed in the input.

## Inspect the forced example

The same mouse, M4, at weeks 7 to 8 has vitreous total 6 → 1. Both eyes must have a decrease. A structural total of 3 → 4 requires exactly one rising eye. Here are two compatible pairs of eye histories. Eye order is arbitrary.

| Hypothetical pair | Vitreous grades | Recorded structure | Explanation under one missed category |
|---|---|---|---|
| A | (2,4) → (0,1) | (1,2) → (2,2) | One earlier missed category in the first eye makes structure (2,2) at both visits. |
| B | (2,4) → (0,1) | (0,3) → (2,2) | The first eye rose by two. A one-category allowance cannot absorb that increase. |

Counting all [72 distinct allocations of the four sums](m4.csv), the rising eye changes by one in 36, by two in 24, and by three in 12. The one-grade cases all permit the explanation in A at a starting vitreous threshold of two. The other 36 have a structural decrease in the fellow eye. Counting each arrangement once is a way to check the calculation. It does not make them equally likely.

**Two anatomical readouts make a stronger demand.** M4’s OCT retinal layer score also rose, from 5 to 7. With a one-category allowance per eye and measurement at starting vitreous grade ≥2, all four hypothetical anatomical grades can stay fixed in 72 of 576 allocations. The OCT increase must then be one point in each eye. At a threshold of four there are no such allocations. An identical additive offset in both modalities cannot explain both flat outcomes because one total rose by one and the other by two. Different responses to visibility remain possible. The [joint enumeration](focal.csv) treats the two modalities separately. OCT layer grade supplies no ERG.

## Seven marked intervals across 12 weeks

Let V and S be the recorded vitreous and structural grades in an eye. A hypothetical fully visible score is T = S + U ≤ 4. U can be positive only at visits with V at or above the chosen threshold. In the primary model it can vary between visits with the same V. To count a **strict explanation**, both T values must stay fixed across the interval, neither eye’s recorded structure can decrease, and each rising S must have a V decline in that same eye. A tie only in the sum fails this test.

| Allowed earlier under-reading | Minimum starting V | Most of 7 strictly explained | Fewest changed eye-visits to attain that maximum |
|---|---:|---:|---:|
| None | Any | 0 | 0 |
| One | 1 or 2 | 7 | 9 |
| One | 3 | 5 | 5 |
| One | 4 | 4 | 4 |
| Two | 1, 2 or 3 | 7 | 7 |
| Two | 4 | 6 | 6 |

Each row admits zero explanations. The minima and maxima are attainable over complete histories. A compatible weekly allocation does not measure how much tissue was actually invisible. The [visibility literature](../clarity/README.md) gives reasons for caution about this direction of error.

**Where the nine visits come from.** Five rises are a single category. M2 weeks 2→3 and M4 weeks 9→10 rise by two. To flatten each of those with one missed grade at most, both eyes must be eligible at the earlier visit. In both cases V totals four, so both must start at two if the threshold is two. They cannot both reach three. At a threshold of four the M6 rise is also out of reach.

**A source of falsifiable predictions.** For all seven to have this explanation at threshold two, a blinded review would have to allow a missed category in the indicated eye or eyes at each of these specific visits. Confirming a fully visible earlier assessment of either eye in M2 week 2 or M4 week 9 would rule out that complete explanation under this assumption. The test is conditional on matching the plotted grades and on the review establishing no earlier miss of that size.

| Mouse | Earlier weeks needing a miss | Minimum affected eye-visits |
|---|---|---:|
| M1 | 11 | 1 |
| M2 | 2, both eyes | 2 |
| M3 | 11 | 1 |
| M4 | 7 and 9, both eyes at week 9 | 3 |
| M5 | 9 | 1 |
| M6 | 5 | 1 |

Nine is 6.25% of 144 eye-visits, concentrated in seven selected mouse-weeks. A randomly placed 6.25% error rate would have a different effect. A budget of three well-placed misses can explain at most three intervals, five misses can explain five, and six still explain at most five. [Full cost curves](costs.csv) show all attainable counts.

## Stress tests

* **No trading off the other eye.** A complete nine-visit [example](histories.csv) named one-free-2 has zero new structural declines, zero opposing movements between eyes within either grade, and zero residual instances of a V decline with T increase anywhere. It contains nine eye-level recorded disagreements in the seven marked intervals. If T must never decrease, 12 changed eye-visits are necessary and sufficient. M1 week 5 and M2 weeks 7 and 8 account for the extra three. This latter premise is impossible at V ≥3 or ≥4 because M1 week 5 totals V = 2, S = 0 after S = 1. An impossible premise gives no estimate.
* **Changing V as a requirement.** If U can change only in the direction of a simultaneous V change, seven are still feasible at one grade and threshold two. Adding both a never-decreasing T and no opposing movements makes this restricted model infeasible. M1’s recorded decline requires new concealment when total V is falling. The primary calculation allows visibility to differ for reasons beyond V.
* **One shared conversion rule.** Force the same nondecreasing offset for a given eye-level V across every eye and week, zero at V = 0. Enumerate every rule capped at one or two, disallowing T above four. At most **five** of seven can be explained with a cap of one, requiring at least **42** changed eye-visits at that maximum. With cap two, six can be explained for at least 43 changed visits. The more flexible nine-visit result depends on where errors can be placed.
* **Source sensitivity.** Six of the eight complete plot readings satisfy the reported structural limits. In those six, the one-grade threshold-two maximum is all 6–8 marked intervals, for 8–10 changed eye-visits. The other readings fail the terminal count. Removing M4 leaves five marked intervals, and loses the one forced same-eye example. The hypothetical cap T ≤3 also permits all seven in the nominated reading.

## What to reproduce

[Plan](PLAN.md) · [Independent proof](../proof/README.md) · [Grid](grid.csv) · [Additional assumptions](scenarios.csv) · [Full histories](histories.csv)

From this folder run the following with Python 3.10 or later. No external package is required. Only adding the optional write flag to either generator replaces its CSV outputs.

```sh
python -B exact.py
python -B focal.py
python -B check.py
```

At each visit [eyes.py](eyes.py) lists all allocations of the recorded sums and all eligible offsets per eye. Consecutive visits share a single state. For each end state and event count keep a prefix minimizing the number of changed eye-visits, then total grade points, then the remaining counters in the displayed column order. Future possibilities depend only on that state. Combine feasible counts across mice. The terminal grade-3 constraint factors because every eligible complete reading requires every mouse to attain its own minimum number of terminal grade-3 eyes. A [separate shortest-path calculation](../proof/proof.py) instead tests exact event subsets and jointly enumerates terminal counts. The two methods agree on all 384 rows, including the 144 infeasible settings.

### Table guide

The primary six cases are defined in the [independent check](../proof/README.md). Additional cases include linked (U changes require V changes of the same sign), linked_bc (plus b and c), nonew (no new structural falls or opposing events), pure (also excludes offsets and reversals of recorded opposing events), and allflat (as pure with T never decreasing). In scenarios.csv the target identifies the **single optimized quantity**. Reciprocal allows hidden opposing movements if the directions of V and S are opposite in every changing eye. Total tie and reversal concern only summed T among marked intervals. Other targets count eye-intervals across **all** 132 slots. Observed counts recorded opposing events, residual counts V down with T up, new_events is the subset of residuals with no S rise, ties and reversals describe T among recorded opposing events. A curve digit at each V from zero to four fixes U. The extra score columns describe one least-cost witness, not separate extrema. Offsets counts mouse-intervals with opposing changes between eyes within a recorded grade. Blank extrema indicate infeasibility. Left and right in histories.csv are arbitrary labels in constructed examples.
