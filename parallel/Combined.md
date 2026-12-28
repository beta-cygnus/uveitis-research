# How much concurrency can all 65 tasks use?

**Four interchangeable workers can finish in 20 equal steps.** A sequence of 20 dependent tasks rules out any faster schedule even with unlimited workers. Four specialists keeping their original assignments need 22 steps. Two task transfers suffice to reach 20.

| Workers | Assignment | Y steps | Z steps | Minimum total | Idle worker-steps | Work per step | Capacity used |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Interchangeable | 57 | 8 | 65 | 0 | 1.00 | 100% |
| 2 | Interchangeable | 29 | 5 | 34 | 3 | 1.91 | 95.59% |
| 3 | Interchangeable | 20 | 4 | 24 | 7 | 2.71 | 90.28% |
| 4 | Interchangeable | 16 | 4 | 20 | 15 | 3.25 | 81.25% |
| 4 | Fixed roles | 18 | 4 | 22 | 23 | 2.95 | 73.86% |
| 4 | One transfer | 17 | 4 | 21 | 19 | 3.10 | 77.38% |
| 4 | Two transfers | 16 | 4 | 20 | 15 | 3.25 | 81.25% |

## Why these are exact minima

In the [register](../tasks.csv), all 56 other Y tasks precede Y11, which precedes every Z task. The phases cannot overlap. Z8 in turn requires all seven other Z tasks. The [16-task Y chain](Graph.md) ends at Y11 and continues through Z1 → Z5 → Z6 → Z8.

For P interchangeable workers, Y requires at least max(16, 1 + ceil(56/P)) steps. Z requires at least max(4, 1 + ceil(7/P)). The final task of each phase occupies its own step. The [checker](combined.py) reuses [the Y solver](dag.py) on each phase, combines the schedules and verifies that they meet the sum of those lower bounds. For example, with two workers Z can run in five batches of tasks numbered (1,3), (4,5), (2,6), (7), (8).

With one specialist per original role and at most k task transfers **across both phases**, Lead still has at least 18 − k Y tasks. The lower bound becomes max(16, 18 − k) + 4. The [specialist schedules](owners/README.md) reach it by leaving all Z assignments intact and, where allowed, moving Y06 then Y10 to Rodent. The same four Z steps work in each case. [Setup costs](Cost.md) can erase the advantage of moving both timing tasks.

| Step after Y11 | Lead | Evidence | Rodent | Animal |
|---:|---|---|---|---|
| 1 | Z1 | Z3 | Z2 | Z4 |
| 2 | Z5 | — | — | Z7 |
| 3 | — | Z6 | — | — |
| 4 | Z8 | — | — | — |

## Scope and replay

Each task uses one worker for one step. Prerequisites finish before the next step. Earlier work is complete. The calculation excludes external evidence gaps and assumes no cost for switching, coordination or acquiring skills. Transfers require that the recipient can perform the timing work. Work per step equals the modeled speedup over 65 serial steps. Research throughput was not measured. The [separate timing experiment](release/Results.md) concerns local verification commands.

Run `python -B -S parallel/combined.py --show` from the repository root. Omit `--show` for just the totals. The replay checks the phase boundary, every original dependency within scope, completion of prior prerequisites, coverage, worker capacity, specialist assignments and the lower bounds. A dash indicates an idle worker.
