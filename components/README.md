# A vitreous decline and a falling total tell different stories

**The one forced same-eye example occurs while the six-component score rises.** For M4 at weeks 7–8, the summed vitreous grade fell from 6 to 1. Both eyes necessarily fell. The fundus structural grade rose from 3 to 4. One eye necessarily rose. The complete score went from 34 to 36. A review triggered only by a decline in the total would have skipped that interval.

At weeks 9–10 in the same mouse, vitreous fell by three, structure rose by two and retinal-layer grade rose by one. The other three components were already at their maximum. The total remained **39**. The three observations concern different features and are not interchangeable.

[Shome et al.](https://doi.org/10.3390/biomedicines11072022) and [the thesis](../theses/README.md) report the same six mice. A [second source check](../validation/Vector.md) resolves earlier transcription alternatives. The clinical score here is an animal grading scale. Every result concerns recorded categories. No image visibility, lesion onset, functional loss or treatment effect can be inferred.

## What a report would find

We counted the 66 successive pairs of weeks from weeks 1 through 12. A rise or fall means at least one point. S is fundus structural damage and R is OCT retinal-layer grade. Each row defines a different set of declining bilateral scores. The rows share data and denominators vary.

| Falling score | S rose among falls | Contributing mice | S and R both rose among falls | S rose among all other intervals |
|---|---:|---:|---:|---:|
| Six components | 1/12 | 1 | 0/12 | 24/54 |
| Exclude S | 3/14 | 3 | 1/14 | 22/52 |
| Exclude S and R | 4/15 | 3 | 2/15 | 21/51 |
| Vitreous alone | 7/23 | 6 | 2/23 | 18/43 |

**The single full-score exception is vulnerable.** M6 weeks 5–6 had a total of 23 → 21 and S of 1 → 2. The source caption conflicts with those S values. Dropping the three intervals that touch either disputed week gives **0/11** for the total and **6/22** for vitreous. Dropping M6 entirely gives 0/10 and 6/19. Removing M4 eliminates the forced example. Requiring changes of two points in both scores gives 0/11, 1/12, 1/10 and 2/14 respectively in the original sample. [All exclusions and changes](bilateral.csv) · [Interval differences](changes.csv)

**Why the definition matters.** If S rises by a point, the other five components have to fall by at least two for the total to fall. This arithmetic suppresses a possible discordance. Omitting S and R reduces that direct overlap. The remaining components still include fundus scores affected by visibility. The non-decline columns also show that rising S was common outside falling intervals. Repeated measurements and ceiling effects preclude treating these numbers as independent failure rates.

## What is logically required within an eye?

Let D count individual eye intervals meeting the chosen decline and N count the subset where S also rises in that eye. We tested every feasible allocation of the observed sums at the level of those counts, preserving a consistent history. The table gives attainable limits for N and N/D, with numerator and denominator paired. The same construction need not attain both endpoints. The denominator for the last column includes only declining eyes on weeks when their mouse's bilateral score also declined.

| Score | N in 132 eye intervals | N/D across all weeks | N within bilateral declines | N/D within bilateral declines |
|---|---:|---:|---:|---:|
| Six components | 0–51 | 0/73 to 51/53 | 0–10 | 0/22 to 10/12 |
| Exclude S | 0–52 | 0/73 to 52/54 | 0–13 | 0/24 to 13/15 |
| Exclude S and R | 0–52 | 0/72 to 52/54 | 0–14 | 0/24 to 14/16 |
| Vitreous alone | 1–51 | 1/64 to 51/56 | 1–21 | 1/33 to 21/26 |

Only the vitreous definition forces an event. Its lower bound remains one if S may reach four and terminal constraints are removed. Requiring a two-point decline and a two-category S rise brings every minimum to zero. Extremes allow opposing movements between eyes, arbitrary changes week to week within the grading rules and unobserved associations among components. These are sharp logical bounds under those assumptions. They are too wide to estimate a population frequency.

**Implication for an archive review.** Keep a separate structural column and inspect changes in each component even when the total stays level. If the claim is about a falling total, start with the reported M6 discrepancy. If it is about vitreous clearing, M4 weeks 7–8 are more informative. Establish side and comparable fields from original records. A [missed category](../model/README.md) could still account for the M4 structural change.

## Reproduction

[Analysis plan](PLAN.md) · [Numerical projection](projection.csv) · [Exact bounds](bounds.csv) · [Constructed histories](witnesses.csv) · [Second algorithm](independent/README.md) · [Visibility sensitivity](Visibility.md) · [Independent check](vcheck/README.md)

Use Python 3.10 or newer in the project root. The default commands read and compare existing files. The projection is checked against four panel fingerprints. Adding `--pdf PATH` to the first command with pypdf 6.21.4 installed recomputes the projection from the [original file](../theses/README.md). The underlying grading figures are also published in [Appendix A](https://www.mdpi.com/2227-9059/11/7/2022#app1-biomedicines-11-02022), CC BY 4.0. This project distributes calculated summaries and hypothetical allocations. It does not redistribute the thesis.

```text
python -B components/input.py
python -B components/summary.py
python -B components/limits.py
python -B components/test_limits.py
python -B components/independent/test_graph.py
```

At each visit the first three fundus components have pooled sum `three`. An arbitrary eye can contribute any integer from `three − upper` to `upper`, where `upper` sums the smaller of four or the bilateral score for each component. This follows by adding contiguous integer ranges. Add the eligible ranges for V and R and the explicit S allocation as appropriate. The other eye is determined. The primary cap on recorded S is 3 with exactly six terminal grade-3 eyes. Other component caps are 4.

For each possible pair of eye scores and S grades the algorithm keeps a bit set for each reachable value `133 D + N`. The stride exceeds the maximum N, which prevents carry. Transitions add the counts of both eyes. Successive transitions share the same intermediate visit. Terminal sets are combined across mice by adding all pairs of reachable values while tracking the terminal count. Backtracking supplies 96 checked histories, one for each of four limits across 24 settings. Each witness has six rows of 12 values in time order. A and B are arbitrary labels. No observed side is recovered. A second solver uses unordered pairs, both orientations of each transition and integer fractional optimization. All 24 numerical rows agree including ties.
