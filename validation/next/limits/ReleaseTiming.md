# How much faster is the expanded verification?

**Keep four slots and prioritize long checks.** The same 75-command replay fell from **73.21 to 24.66 seconds**. That is **2.97×** the single-slot throughput. Four slots saved 5.45 seconds against three. Reordering the work saved 4.87 seconds (16.5%) against the four-slot alternative. Four was the smallest tested pool within 5% of the fastest median.

[Plan and fixed revision](https://github.com/beta-cygnus/uveitis-research/blob/cd9708785167f8d4fb99a401c5e9d431dc63ed92/validation/next/limits/ReleaseTimingPlan.md) · [Every duration](release_times.json) · [Check the arithmetic](measure_release.py) · [Research schedule](speedreview/README.md) · [All current release checks](Checks.md)

## Identical software workload

| Slots | Wall time range, s | Median, s | Speedup | Efficiency | Amdahl time, s |
|---:|---:|---:|---:|---:|---:|
| 1 | 71.73–73.28 | 73.21 | 1.000× | 100.0% | 73.21, fitted |
| 2 | 48.74–49.10 | 48.90 | 1.497× | 74.9% | 48.90, fitted |
| 3 | 30.06–30.20 | 30.11 | 2.431× | 81.0% | 40.79, predicted |
| 4 | 24.31–24.71 | 24.66 | 2.969× | 74.2% | 36.74, predicted |
| 4, appended | 29.39–29.60 | 29.53 | 2.479× | 62.0% | Separate order |

The revised order starts both full population searches, the four-pixel proof and the early peak computation. The comparison appends 18 later checks to the older 57-command order. That older order already starts several long commands early. The test changes submission order, retaining the same 75 commands, four slots and input files. Paired time reductions were 16.49%, 16.51%, 17.28%. This is an ordering comparison on this particular collection of tasks.

## Amdahl check

The fixed-work model is `T(p) = T(1) × [s + (1−s)/p]`. From the first two medians, `s = 2 T(2)/T(1) − 1 = 0.335839`. That fit predicts 40.79 seconds on three slots and 36.74 on four, 35.5% and 49.0% above the observations. A fraction derived retrospectively from the four-slot result alone is 0.115719. A single fixed fraction fails to predict this machine's scaling. We therefore use the measurements for local scheduling and the [dependency proof](Schedule.md) for the research plan.

Four-slot efficiency was 74.2%. Inside the four-slot driver, median summed command duration was 97.55 seconds and the median longest command was 18.40 seconds. The priority order raised the median share of occupied slot time from 80.83% to 99.21%, even as summed command time rose from 95.09 to 97.55 seconds. Fewer slots sat idle toward the end of the run. A waiting subprocess counts as occupied. This statistic measures neither CPU utilization nor research-agent time.

## What was measured

The test used the full anonymous [source download](https://github.com/beta-cygnus/uveitis-research/tree/cd9708785167f8d4fb99a401c5e9d431dc63ed92) on one shared machine with Python 3.12.14 and Node v24.15.0. Its 1,191 files were checked against the Git archive and again after execution. One warm-up preceded 15 timed runs. All 1,125 command observations completed, including the offline Waves browser check in every run. Wall time includes launching the driver and collecting results. The machine was not reserved exclusively. Three repetitions per condition describe local variation only.

The [earlier 56-command queue](Queue.md) achieved 3.12× on its own revision. This larger workload adds browser and verification tasks. A difference in speedup across revisions cannot isolate the effect of the change in order. The additional Peak worksheet and independent subdivision checks, downloads, earlier suites, publication, literature work and data access are outside this timed comparison. These ratios must not be multiplied.

## Reproduce

Run `python -B -S measure_release.py` here to verify the record. The ordered names index each run's durations. Condition 0 means four workers with later checks appended. The checker verifies four runner and plan hashes, all conditions and command names. For a new experiment use the exact commit above with the [local dependencies](Checks.md). From its limits directory run the following command, saving standard output separately. The argument labels the record. It does not select or verify a checkout.

```
python -B -S measure_release.py --measure cd9708785167f8d4fb99a401c5e9d431dc63ed92
```
