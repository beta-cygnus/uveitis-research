# What if each task must stay with its specialist?

**Fixed ownership costs two steps on this graph.** With one worker each for Lead, Evidence, Rodent and Animal, the 57 published Y tasks need exactly 18 equal steps. The [16-step schedule with interchangeable workers](../Graph.md) becomes attainable if just one additional specialist can also do the two timing assignments. This is a capacity calculation. No research time or staff proficiency was measured.

| Reassignments allowed | One feasible choice | Minimum steps | Idle worker-steps | Work per step | Capacity used |
|---:|---|---:|---:|---:|---:|
| 0 | Original owners | 18 | 15 | 3.17 | 79.17% |
| 1 | Y06 to Rodent | 17 | 11 | 3.35 | 83.82% |
| 2 or more | Y06 and Y10 to Rodent | 16 | 7 | 3.56 | 89.06% |

### Proof of optimality

The [published register](../../tasks.csv) assigns 18 tasks to Lead, 14 to Evidence, 13 to Rodent and 12 to Animal. With at most k changes to individual task owners, Lead must still do at least 18 − k tasks. Independently, the following 16 tasks must occur in strict sequence.

```text
Y04 → Y13 → Y15 → Y21 → Y23 → Y27 → Y35 → Y38
    → Y40 → Y43 → Y29 → Y47 → Y49 → Y52 → Y54 → Y11
```

Thus at least max(18 − k, 16) steps are necessary. [The checker](owners.py) supplies all three schedules achieving the bound and validates each original dependency. Two transfers are both necessary and sufficient to reach 16. They save 2/18 or 11.11% of modeled elapsed steps compared with fixed ownership. Peak concurrency is four in all three schedules. Average concurrency is 57 divided by the number of steps.

### One schedule reaching 16

Each entry gives the numeric part of a Y task. The two reassignments are bold. Empty slots cannot be counted as work.

| Step | Lead | Evidence | Rodent | Animal |
|---:|---:|---:|---:|---:|
| 1 | 01 | 04 | 02 | 03 |
| 2 | 16 | 13 | 12 | 14 |
| 3 | 22 | 15 | 18 | 17 |
| 4 | 24 | 21 | 19 | 20 |
| 5 | 28 | 23 | 25 | 26 |
| 6 | 05 | 27 | 32 | 31 |
| 7 | 36 | 35 | 33 | 34 |
| 8 | 42 | 38 | 41 | 39 |
| 9 | 07 | 40 | **06** | 45 |
| 10 | 43 | — | 37 | 30 |
| 11 | 29 | 08 | 44 | — |
| 12 | 50 | 48 | **10** | 47 |
| 13 | 49 | 51 | 46 | — |
| 14 | 09 | 53 | 52 | — |
| 15 | 54 | 55 | 56 | 57 |
| 16 | 11 | — | — | — |

The rodent specialist would need to handle the fixed-queue timing check at step 9 and parallel-work audit at step 12. The calculation assumes equal durations on either worker, no transfer overhead, one task per worker per step, availability of completed earlier prerequisites and no extra dependencies. It counts one reassignment per moved task, even if the same person receives both. If those skills or time are unavailable, the fixed-owner case is the relevant one. Real research can involve variable durations, new questions, independence requirements and unavailable external data. Numerical runtime belongs to the [separate timing trial](../kernels/README.md).

### Check locally

Run from the repository root using Python 3.10+ and its standard library.

```text
python -B -S parallel/owners/owners.py --show
python -B -S parallel/owners/test_owners.py
```

Use `--tasks PATH` with either command to inspect another copy of the published register. The checker pins just the Y01–Y57 identifiers, owners and predecessor lists. Later tasks and timestamps do not enter this calculation.
