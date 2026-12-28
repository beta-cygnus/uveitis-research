# What four workers actually saved

**Four workers completed the 660-case check in 366 ms with a fresh pool and 182 ms with a reused pool.** The ratios of median times were **1.49×** and **3.11×**, respectively. The ideal prediction was 3.79×. Four workers were fastest among the tested configurations. A single local pass is already under one second. Reuse a pool for repeated sweeps, and leave isolated checks simple if saving about 0.18 seconds is immaterial. This workload gives no reason to rent cloud capacity.

[End-to-end replay timings](Batch.md) · [Timing plan](PLAN.md) · [Frozen predictions](prediction.json) · [Elapsed times](runs.csv) · [20-task schedule proof](Schedule.md) · [Current graph](../../../TASKS.md)

| Workers | Ideal speedup | Fresh pool, ms | Speedup | Reused pool, ms | Speedup |
|---:|---:|---:|---:|---:|---:|
| 1 | 1.00× | 544.50 | 1.00× | 565.14 | 1.00× |
| 2 | 1.96× | 503.68 | 1.08× | 338.31 | 1.67× |
| 3 | 2.89× | 401.89 | 1.35× | 237.91 | 2.38× |
| 4 | 3.79× | 365.80 | 1.49× | 181.93 | 3.11× |

## What Amdahl’s law predicts

Five serial calibrations put a median fraction s = 0.01821765 of elapsed time in preparation, assembly, validation and digest calculation. The remaining 55 computations, one per animal and slope, could run concurrently. If their cost divides evenly and the overhead is zero, the time ratio on p workers is s + (1−s)/p. Its reciprocal is the speedup. Substituting p = 4 gives 3.7927. We wrote those predictions **before** running any worker comparison.

The four-worker fresh pass saved 178.70 ms at the median. With reuse, the comparison saved 383.20 ms. Across four paired rounds, four-worker speeds ranged from 1.43–1.57× fresh and 2.77–3.20× reused. Rounds rotate worker order within each condition. They cannot fully control background load or order effects across conditions. Communication, child process startup, uneven costs and contention are absent from the ideal equation. These results measure elapsed software time on this Windows system running Python 3.12.14, with no hardware generalization. They are not a measured speedup of literature review.

## Two different limits

For the [twenty dependent research tasks](Schedule.md), unit durations and four interchangeable workers give a **seven-stage optimum**, or 2.86× over 20 serial stages. The [certificate](schedule.py) proves the lower bound and checks all dependencies and status links. Merely fitting the one- and two-worker abstract schedules to Amdahl’s formula predicts 6.5 stages with four workers. The actual graph requires seven. The measured fraction for the numerical code above has no role in that schedule.

## Replay

Use `python -B -S schedule.py` for task dependencies and `python -B -S bench.py` to verify stored medians, disjoint timing components, worker order, Amdahl predictions and the exact output digest on a fresh serial pass. `python -B -S bench.py --run-into NEW_DIRECTORY` repeats the benchmark in a new folder and checks every run against the exact answers. It uses only the standard library. The 37 recorded runs comprise five serial calibrations and 32 worker measurements. Three untimed pool warm-ups and the live digest check are additional passes.
