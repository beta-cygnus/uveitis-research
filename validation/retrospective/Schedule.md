# How much parallelism helped

**Four workers cut median verification time from 4.816 to 1.475 seconds on the first 43-command queue.** The measured speedup was 3.26×. Amdahl's law missed the four-worker target. The research schedule and verification queue answer different questions.

[Protocol](TimingPlan.md) · [Current tasks](../../TASKS.md) · [Schedule and diagram checker](flow.py) · [Frozen source](https://github.com/beta-cygnus/uveitis-research/tree/eabefb7b1e068062b06ca6bd02e4e13a0b67fcce)

![Critical paths, convergence and three remaining evidence gaps](../../Retrospective.svg)

## What follows from the dependencies?

Consider the 17 tasks beginning with RA01 after the previous release. Each takes one slot. Up to four workers can take any ready task. Roles describe the work and are not permanently assigned to one worker. This idealized schedule cannot predict research hours.

* The 27 internal edges produce two longest paths. Both run 01 → 02 → 06 → 10 → 11, then either 15 or 16, then 17. Each takes seven slots.
* Tasks 06, 07, 08, 09 and 12 are mutually independent in this graph. The following five chains cover every task, (01 02 06 10 11 15 17), (03 07 14 16), (04 08), (05 09 13), (12). Thus the largest independent set under precedence has size five. A fifth worker cannot shorten the seven-slot critical path.
* Amdahl's ideal model with only the two necessarily solo steps gives a serial share of 2/17. At four workers this would allow 1 / [2/17 + (15/17)/4] = 2.96×. Dependencies impose a stronger limit.
* Both 15 and 16 need every task in 02–14, directly or transitively. Tasks 01 and 17 stand alone. Thus at least max(7, 2 + ceil(13/p) + ceil(2/p)) slots are necessary. The schedules below meet the bound. Parentheses denote simultaneous work. The [checker](flow.py) verifies the prerequisites, paths, width and capacity against the live register.

| Workers | Attainable slots | Ideal speedup | One schedule |
|---:|---:|---:|---|
| 1 | 17 | 1.00× | 01 through 17 in order |
| 2 | 10 | 1.70× | 01 (02 05) (03 04) (06 09) (07 08) (10 13) (12 14) 11 (15 16) 17 |
| 3 | 8 | 2.13× | 01 (02 03 05) (04 06 07) (08 09 10) (11 13) (12 14) (15 16) 17 |
| 4 | 7 | 2.43× | 01 (02 03 04 05) (06 07 08 09) (10 12 13 14) 11 (15 16) 17 |

The team used four concurrent agent slots for independent source searches, grading and electrical analyses, review and integration. There was no serial repeat of discovery. No agent speedup is claimed.

## What happened on the first frozen queue?

Windows host, 16 logical processors reported, Python 3.12.14 and Node.js 24.22.1. Each of the 43 checks runs in a fresh child process. They include frozen aggregate tests as well as calculations. A four-worker smoke test preceded the formal pilot. The [protocol](TimingPlan.md) excludes the pilot and measures eight balanced blocks. The 1,419 job records include all 33 passes. Outputs matched the pilot throughout.

| Workers | Median wall time, s | Min to max, s | Speedup | Efficiency | Amdahl forecast, s |
|---:|---:|---:|---:|---:|---:|
| 1 | 4.816 | 4.510–5.483 | 1.000× | 100% | Fit |
| 2 | 2.381 | 2.336–2.834 | 2.023× | 101.13% | Fit |
| 3 | 1.653 | 1.598–2.015 | 2.914× | 97.12% | 1.569 |
| 4 | 1.475 | 1.309–1.528 | 3.264× | 81.60% | 1.163 |

**The model failed.** Fitting the one- and two-worker medians gives f = 2T₂/T₁ − 1 = −0.011223. This cannot be interpreted as a physical fraction. The two-worker ratio is sensitive to run variation. Only two of eight paired blocks beat 2×. Retaining the unclipped value, predictions undershoot the observed times by 5.06% at three workers and 21.15% at four. The four-worker error also fails the 10% tolerance. The effective residual calculated separately at four workers is 7.52%. It includes overhead and variability.

**Operational choice.** All eight four-worker runs beat every three-worker run. Four workers satisfy the 5% rule for minimum latency. Three workers take 0.177 seconds longer at the median while using 4.96 versus 5.90 worker-seconds of reserved capacity. Those products of time and worker count are not energy or CPU-time measurements.

The median of the eight paired one-to-four ratios is 3.36×. Dropping any block gives a ratio of medians between 3.16× and 3.36×. At four workers median occupation is 97.35% of available pool time. Summed child durations rise from 4.81 to 5.74 seconds at the median. Idle time cannot explain the whole difference. On the serial job medians, the ideal load floor is 1.193 seconds, the fixed pilot order gives 1.231, and sorting by serial medians gives 1.228. This is below a 5% scheduling improvement.

[Input hashes](runtime/initial/inputs.csv) · [Run times](runtime/initial/runs.csv) · [Per-command timings and output hashes](runtime/initial/jobs.csv) · [Diagnostics](runtime/diagnose.py)

To reproduce the first verification with later project files, extract the [frozen queue](https://github.com/beta-cygnus/uveitis-research/archive/eabefb7b1e068062b06ca6bd02e4e13a0b67fcce.zip) separately. Run its own `validation/retrospective/runtime/replay.py --verify PATH_TO_INITIAL` with the absolute path of this release's initial measurements. Append `--jobs 4` for a fresh output comparison in a matching environment. Different platform line endings can change the output hashes. From this directory run `python -B -S runtime/diagnose.py runtime/initial` to reproduce the block and dispatch calculations and `python -B -S flow.py --check` for the graph.
