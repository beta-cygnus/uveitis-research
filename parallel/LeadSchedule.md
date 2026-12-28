# How many workers can shorten the 16-task graph?

**Four interchangeable workers reach the five-wave minimum.** This is a scheduling calculation for a fresh traversal of the [L tasks](../tasks.csv). Each task occupies one worker for one equal unit, with no handoff cost. Z8 is complete. Of 27 prerequisite arrows, six come from Z8 and 21 are internal. The three external evidence questions remain open. The calculation ignores owner specializations and task durations. It does not estimate remaining work or research elapsed time.

| Workers | Minimum waves | Ideal speedup | Occupied slots | One optimal assignment, using L task numbers |
|---:|---:|---:|---:|---|
| 1 | 16 | 1× | 16/16 | 01 → 06 → 02 → 03 → 04 → 05 → 10 → 13 → 14 → 07 → 08 → 09 → 11 → 15 → 16 → 12 |
| 2 | 9 | 1.78× | 16/18 | 01 02 → 03 06 → 04 05 → 10 13 → 07 14 → 08 09 → 11 15 → 16 → 12 |
| 3 | 6 | 2.67× | 16/18 | 01 02 03 → 04 05 06 → 10 13 14 → 07 08 09 → 11 15 16 → 12 |
| 4 | 5 | 3.20× | 16/20 | 01 02 03 04 → 05 06 14 → 07 08 10 13 → 09 11 15 16 → 12 |

Tasks in a group run together. Each arrow starts the next wave. L12 depends directly or indirectly on all 15 other tasks. With p workers this requires at least 1 + ⌈15/p⌉ waves. The chains 01 → 06 → 10 → 15 → 12 and 01 → 06 → 13 → 11 → 12 each require five. The assignments attain the larger bound at every worker count shown. A fifth worker cannot shorten either chain. For the final review, L09 and L11 can proceed independently once their respective inputs are ready.

**Amdahl consistency check.** Fitting T(p) = 16[f + (1−f)/p] to the one- and two-worker schedules gives f = 1/8. It predicts 6⅔ and 5½ waves at three and four workers, 11.1% and 10% above the exact optima. Its implied speed limit of 8× exceeds the graph ceiling of 3.2×. The fitted fraction absorbs unused capacity and cannot represent all dependency constraints.

The [separate timed profile trial](../validation/profiles/parallel/README.md) measured a **1.224×** median-based speedup at four workers. Its one- and two-worker fit gave f above one and missed the four-worker median by **45.3%**. That trial covers a Python batch. Neither comparison measures the speedup of scientific discovery.

Run `python -B -S parallel/lead_schedule.py` from the repository root. It computes longest remaining chains, prioritizes ready tasks on longer chains, then checks every assignment against capacity, prerequisites and the lower bounds. The matching bounds certify optimality here. The priority rule alone gives no general guarantee.
