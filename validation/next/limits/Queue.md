# Four slots cut the verification time to 18.51 seconds

**Use a single queue with four local workers.** The measured speedup was **3.12×** over one worker, with 78.1% parallel efficiency. A fourth worker saved 4.42 seconds against three. The fixed job set included 56 offline numerical checks from [this frozen revision](https://github.com/beta-cygnus/uveitis-research/tree/50d9e9cccb0039c24166cc0ed54ed9d8fcc76c50/validation/next/limits). It excludes the browser, later extensions, older suites, publishing and research itself.

[Timing plan](https://github.com/beta-cygnus/uveitis-research/blob/50d9e9cccb0039c24166cc0ed54ed9d8fcc76c50/validation/next/limits/QueuePlan.md) · [All 840 command intervals](queue.json) · [Check the arithmetic](queuebench.py) · [Compute kernel](Batch.md) · [Agent schedule](speedreview/README.md)

## Measured wall time

| Slots | Min to max, s | Median, s | Speedup | Efficiency | Amdahl time, s |
|---:|---:|---:|---:|---:|---:|
| 1 | 55.90 to 66.15 | 57.80 | 1.000× | 100% | 57.80, fitted |
| 2 | 36.74 to 37.55 | 36.86 | 1.568× | 78.4% | 36.86, fitted |
| 3 | 22.59 to 23.09 | 22.94 | 2.520× | 84.0% | 29.88, predicted |
| 4 | 18.41 to 18.64 | 18.51 | 3.122× | 78.1% | 26.39, predicted |

The single queue starts the three longest simulations and the largest independent count first. Each gets a single computation slot. A separate strategy checks the other jobs in a four-worker pool, then gives all four workers to each of the three large scans in turn. Its median was 23.320 s. Against that strategy the single queue reduced time by **20.6%**. Paired round reductions were 22.89%, 20.61% and 20.00%. This changes both ordering and worker allocation. It does not isolate the effect of either. Four was the smallest tested pool within 5% of the fastest median.

## Does one Amdahl fraction predict the result?

Amdahl's fixed-work model is `T(p) = T(1) × [s + (1−s)/p]`. Fit only the first two rows. The implied serial fraction is `2 T(2)/T(1) − 1 = 0.275312`. The three-worker prediction is **30.3% too long** and the four-worker prediction **42.5% too long**, relative to the respective observed medians. The fraction inferred separately at four workers is 0.093700. An invariant fraction is a poor description of this queue. This discrepancy is part of the result.

Worker occupancy and speedup measure different things. Median command intervals summed to 57.717 s on one slot. With durations unchanged and perfect overlap, a four-slot lower bound from this work would be about 14.43 s. The median longest single command was 14.06 s. At four slots the summed durations rose to 73.481 s and the longest command to 18.432 s. Command intervals occupied about 99.1% of available slot time, including work waiting on subprocesses. High occupancy cannot prevent contention or make commands take equally long. These are elapsed intervals, not CPU utilization readings. The machine was not reserved exclusively.

## Recheck

From this folder, `python -B -S queuebench.py` checks the stored observations, job lists, overlap and predictions. For fresh measurements use the [specified snapshot](https://github.com/beta-cygnus/uveitis-research/tree/50d9e9cccb0039c24166cc0ed54ed9d8fcc76c50) with Python and Node on PATH. Run the command below from its limits folder and save standard output separately. The commit argument labels the snapshot and does not check out code.

```
python -B -S queuebench.py --measure 50d9e9cccb0039c24166cc0ed54ed9d8fcc76c50
```

The experiment used Python 3.12.14 and Node 24.15.0. An untimed warm-up preceded three rounds for each of five conditions. All 15 timed commands exited successfully and each verified its 56 component commands. Three samples per condition characterize a local replay only. The [3.59× simulation speedup](Batch.md) and the [seven-stage task schedule](Schedule.md) concern different work. Do not multiply these ratios or claim an elapsed agent speedup.
