# Can the lead cover both tasks in seven stages?

**Only with help on one of them.** The [task table](../../../../tasks.csv) assigns both U03 (gain evidence) and U06 (the published group comparison) to Lead. If each owner label has one available person, the shortest schedule takes eight equal stages. On a future run, assigning U06 to Methods lets four slots finish in seven. This changes no historical attribution.

| Unit-duration model | 1 slot | 2 slots | 3 slots | 4 slots | 5 slots | 19 slots | Four-slot speedup |
|---|---:|---:|---:|---:|---:|---:|---:|
| One task per recorded owner at a time | 19 | 11 | 8 | 8 | 8 | 8 | 2.375× |
| Delegate U06 to Methods | 19 | 11 | 8 | 7 | 7 | 7 | 2.714× |
| Interchangeable slots | 19 | 11 | 8 | 7 | 7 | 7 | 2.714× |

K09 is already complete. U01 must run first. Both U03 and U06 must finish before U08. With one lead they occupy at least two stages. The remaining chain U08 → U13 → U15 → U09 → U12 needs five more. The following schedules attain the respective bounds. Numbers refer to U tasks.

| Stage | Recorded owners constrained | Future delegation |
|---|---|---|
| 1 | 01 | 01 |
| 2 | 02 03 04 05 | 03 04 05 06 |
| 3 | 06 07 14 17 | 02 07 08 14 |
| 4 | 08 18 | 11 13 17 18 |
| 5 | 11 13 19 | 15 16 19 |
| 6 | 15 16 | 09 10 |
| 7 | 09 10 | 12 |
| 8 | 12 | |

**Amdahl check.** U01 and U12 each run alone. Treating the other 17 units as perfectly divisible gives an optimistic serial fraction of 2/19. At four slots the ceiling is `1 / [2/19 + (17/19)/4] = 3.04×`. Whole tasks require at least `2 + ceil(17/4) = 7` stages. The dependency chain and the owner constraint explain the remaining limits. The serial fraction here describes two isolated stages in a model. The [local timing runs](../Batch.md) measure a separate computation. The task table records status updates, sometimes several together, without paired start and finish times or a controlled single-agent run. No end-to-end research speedup can be inferred.

Run `python -B -S check.py` here. The [independent check](check.py) enumerates all legal nonempty subsets of ready tasks, allowing unused slots. For each completed set it minimizes one stage plus the remaining stages, caching the result. It checks both schedules and all table entries for the 36 internal links. It repeats the calculation after removing the three added links U04 → U07, U08 → U11 and U18 → U15. The earlier 33-link graph gives the same minima.
