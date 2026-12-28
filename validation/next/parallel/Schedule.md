# How much can parallel work shorten this review?

**Four interchangeable workers can complete the 20 tasks in seven equal stages.** A fifth and sixth cannot shorten that schedule. Seven reach the six-stage limit, a maximum speedup of 3⅓×. This calculation starts after W7 and replays the full [N graph](../../../TASKS.md). Each task takes one worker for one stage. It ignores variable durations, specialization, coordination and changes in the questions. The three external evidence gates stay open. No observation time or human effort is inferred.

| Workers | Minimum stages | Speedup over one | Occupied slots |
|---:|---:|---:|---:|
| 1 | 20 | 1.00× | 20/20 |
| 2 | 11 | 1.82× | 20/22 |
| 3 | 9 | 2.22× | 20/27 |
| 4 | 7 | 2.86× | 20/28 |
| 5 | 7 | 2.86× | 20/35 |
| 6 | 7 | 2.86× | 20/42 |
| 7 | 6 | 3.33× | 20/42 |

The final dependency check adds the three inputs to N08 from N07, N16 and N17 and the solver input to N13 from N18. They are reused in the linkage and timing tests. The [diagram](../../../SameEye.svg) marks these four edges with dashes. All 33 internal edges and the incoming W7 edge are checked. The minimum stage counts are unchanged.

## Why these are minima

Take any set of tasks that each require at least `a` earlier stages and `b` later stages. If the set contains `n` tasks, a schedule on `p` workers must last at least `a + ceil(n/p) + b` stages. Longest prerequisite and successor chains give those limits for each task.

- N01 and N14 run alone. All 18 others lie between them, giving `2 + ceil(18/p)`. This suffices for one, two and four workers.
- Of those 18, only N12 and N13 can run immediately before N14. The other 16 need at least two later stages and one earlier stage. For three workers, `3 + ceil(16/3) = 9`.
- N05, N06, N07, N15, N16, N17 and N19 each depend on N01. Each also has a successor before N11 → N12 → N14. This gives `5 + ceil(7/p)`. At five and six workers at least seven stages are required. At seven or more the six-task chain cannot shrink.

The [task table](../../../TASKS.md) gives matching schedules for one to four workers. Five and six can reuse the four-worker assignment. A six-stage assignment at seven workers is shown below. Numbers omit the N prefix.

```text
01
05 06 07 15 16 17 19
02 03 08 09 10 18 20
04 11 13
12
14
```

**Amdahl check in abstract units.** Fitting the one- and two-worker optima gives `f = 2 × 11/20 − 1 = 0.10`. Amdahl's formula predicts eight stages at three workers and 6.5 at four. Those predictions undershoot the optima by 11.1% and 7.1% respectively. The implied limiting speedup of 10× conflicts with the six-stage dependency chain. A two-point fit cannot establish maximum parallelism or predict elapsed research time.

Run `python -B -S validation/next/parallel/schedule.py` from the repository root. The script verifies the [register](../../../tasks.csv), current N rows, completed evidence links, prerequisites, diagram and printed schedules. It independently generates feasible schedules by giving priority to longer remaining chains. At each worker count it checks every task, capacity, dependency and lower bound. The matching certificates prove optimality for this graph even though the priority rule is a heuristic.
