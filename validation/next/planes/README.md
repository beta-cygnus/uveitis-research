# Can one scan explain the increase?

**Keep each count and its position. If the question concerns the volume, also check other positions.** The first record tells you whether a change survives losing one section. Three locally consistent increases can still point in the opposite direction from the rest of a sparse sample.

For example, in **TX13-A2 left** the optical counts at file indices 255, 256 and 257 went from **(0, 1, 0) to (6, 8, 7)**. Every later count exceeds every earlier one. Yet 18 disjoint positions in the same eye went from **30 to 11** in total. All these pairs passed the trace screen. This example was selected after inspection. Neither set of positions measures a whole volume or establishes a change in cell burden.

## What information changed the decision?

The [Gutowski arithmetic](../eyes/Evidence.md) asks how much a single plane might contribute to a reported mean. Here the earlier [Bristol archive](../../Bristol.md) analysis already retained individual counts. We could test the implications directly for an **optical proxy**. Different imagery, detector and sampling preclude inferring any of Gutowski's three counts.

In 15 primary eyes, 12 center trios rose and three fell. The comparator was the sign at 18 other positions, nine rises and six falls. Cells below give **same sign / opposite sign**, only among trios meeting each rule. No comparator ties occurred here.

| Center rule | Rise | Fall |
|---|---:|---:|
| Three-plane sum | 7 / 5 | 1 / 2 |
| Sum and largest count at higher visit | 5 / 4 | 1 / 0 |
| Any one removal per visit | 6 / 4 | 1 / 0 |
| Any one matched removal | 6 / 4 | 1 / 1 |
| Sum plus two of three indices agree | 6 / 4 | 1 / 2 |

Deleting each index pair in turn excluded **one corroborated rise and one opposed rise**. Four of the ten remaining rises still opposed the comparator. In TX12 that was 1/4 and in TX13 3/6. After applying the trace screen it was 3/9 across both blocks. A local consistency check alone is insufficient grounds to skip a wider review.

## Does the location matter?

Entries give opposite signs / qualifying trios **after matched deletion**. The 11 fellow eyes belong to the same mice. Each column reuses eyes across rows.

| Indices | Primary rise | Primary fall | Fellow rise | Fellow fall |
|---|---:|---:|---:|---:|
| 255–257 | 4/10 | 1/2 | 1/6 | 1/3 |
| 135–137 | 0/6 | 0/2 | 1/9 | 0/1 |
| 375–377 | 1/6 | 1/1 | 1/7 | 0/2 |
| 136, 256, 376 | 4/9 | 0/1 | 0/8 | 0/2 |

The middle index was already known to be unusually crowded. Do not select a preferred location from these small repeated comparisons. In the spaced layout, matching by filename index retained nine primary rises. Requiring survival under **every** permutation left five, losing two agreements and two disagreements. Index alignment has consequences even without changing any count.

## Exact rules and replay

For rises let x and y be the earlier and later triples, D = sum(y) − sum(x). Reverse visits for falls. Require D > 0 throughout. The maximum-only sufficient rule is D > max(y). Under arbitrary one-plane loss at each visit the exact test is D > max(y) − min(x). This is equivalent to surviving matched deletion under every possible arrangement, since the removed pair can contain those two extrema. With fixed indices the exact test is D > max(yᵢ − xᵢ). Passing it implies at least two positive differences. Two positives alone do not suffice.

[Plan](PLAN.md) · [Counts](counts.csv) · [Results](results.csv) · [Code](planes.py)

Run `python -B -S planes.py` from this folder. Add `--write` to regenerate results. An optional `--models PATH_TO_BRISTOL_MODELS` checks earlier derived tables, `foci/data/scans.csv`, `continuity/planes.csv`, `continuity/transfer_planes.csv` and `simulation/replay_layouts.csv`. With both options it also regenerates the counts. No image download is needed.

* `n` columns give counts by file index. `flagged` lists indices failing a trace screen. The prior detector counted compact 2D contrast maxima at robust score ≥5 in a 448 × 80 pixel band. The same object may appear more than once. No expert labels, physical spacing or cross-visit registration are assumed.
* TX12 compares day 0 with 6, TX13 day 0 with 7. Earlier exclusions of TX12-C1, C2, E4 and TX13-B3 are preserved. The 18 comparator positions are 56 through 456 every 20 except the three anchors. `trace` requires both visits to pass at all three test positions and at least nine comparator pairs. It omits failed comparator pairs.
* `reference_target` includes all eligible comparators in the requested direction. `trio_tie` counts equal sums. `assignment_sensitive` counts trios in the requested direction for which some but not all permutations pass matched deletion. The five rule prefixes follow the first table. Suffixes give comparator direction among retained trios. Never add the two rows' eligible or tied denominators.

**Non-commercial use.** The archived counts and derived results here are scoped to research under the source terms. Derived from Lindsay Nicholson and Amy Ward (2023), [3D OCT Images of Murine Uveitis](https://doi.org/10.5523/bris.ypfrg4sz8jwi2ehjqjubbq526), University of Bristol. Contains information licensed under the [Non-Commercial Government Licence v2.0](https://www.nationalarchives.gov.uk/doc/non-commercial-government-licence/version/2/). No original scans included. No institutional endorsement.
