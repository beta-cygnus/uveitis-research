# When is it worth using four workers?

**Use four for independent verification jobs and one to regenerate the mouse tables.** Parallelism depends on the workload. The delivered [mouse demonstration](../../../Mouse.html) serves saved counts and starts no worker processes.

## The 23-task scheduling proof

[All prerequisites and assignments](../../../parallel/mouse_graph.py) use interchangeable workers, equal-duration tasks and zero setup cost. Earlier work through Z8 is complete. In the first 16 tasks [two chains and a final join](../../../parallel/LeadSchedule.md) imply at least max(5, 1 + ⌈15/p⌉) stages with p workers. The corresponding schedules attain this bound. Task L12 must finish before W1. For the next seven, W1, W6 and W7 cannot overlap the four middle checks. A schedule of 3 + ⌈4/p⌉ stages attains the lower bound. The two stage counts add.

| Workers | L stages | W stages | Exact minimum | Idealized speedup |
|---:|---:|---:|---:|---:|
| 1 | 16 | 7 | 23 | 1.00× |
| 2 | 9 | 5 | 14 | 1.64× |
| 3 | 6 | 5 | 11 | 2.09× |
| 4 | 5 | 4 | 9 | 2.56× |

For example, four workers can check control extraction, the signal definition, an independent solution and the main solver in the same stage. A fifth cannot shorten either critical chain. The four-worker schedule uses 23 of 36 available slots. It describes a fresh traversal of this task list. Actual preparation, reviews and handoffs can overlap differently.

The Amdahl form T(p) = T(1)[f + (1−f)/p] fitted on the first two **stage counts** gives f = 5/23. It predicts 11 stages with three workers and 9.5 with four, 5.56% above the certified nine. Its asymptotic speedup 23/5 exceeds the actual schedule ceiling 23/9. The graph gives the relevant structural bound.

## The separate computer trial

[The plan](Timing-plan.md) fixed the order and forecast rule in [a6140bff](https://github.com/beta-cygnus/uveitis-research/commit/a6140bff4ac4b298eca247ae7e880d11b4f2f368) before measurement. We regenerated all [mouse display calculations](curve.py) in eight jobs covering two sets of peaks and four tolerances. Every job evaluates 100 reductions. The [timing log](times.json) includes one warm-up and all 18 runs. All output digests agreed. The machine reported Windows, CPython 3.12.14 and 16 logical CPUs.

| Workers | Median | Shortest to longest | Speedup using medians | Wins in six rounds |
|---:|---:|---:|---:|---:|
| 1 | 126.44 ms | 124.71–132.48 ms | 1.000× | 6 |
| 2 | 275.71 ms | 267.68–278.39 ms | 0.459× | 0 |
| 4 | 239.46 ms | 234.15–243.08 ms | 0.528× | 0 |

The one- and two-worker medians yield f = 3.361, outside [0,1]. The unclipped four-worker forecast is 350.34 ms, **46.31% too high** against the observed median. The 10% criterion failed. This test includes reading, checking, fresh process startup, data transfer, pool shutdown and a digest. It does not isolate individual sources of overhead. Each four-worker run took longer than every serial run.

For comparison, four workers were faster on the [rabbit solver batch](../parallel/README.md) by 1.224× and the earlier [166-command verification queue](../../../parallel/release/Results.md) by 3.52× including a scheduling change. These are different workloads. We have no controlled serial repeat of literature screening, agent work or discovery.

From the repository root run `python -B -S validation/profiles/mouse/timing.py` to verify source hashes, the saved log and one regenerated result. Only `--run unused-filename.json` measures a fresh trial. Pass a new saved file with `--log filename.json`. The [graph check](../../../parallel/mouse_graph.py) verifies the [23-task chart](../../../Mouse.svg), all 37 arrows and the combined schedule.
