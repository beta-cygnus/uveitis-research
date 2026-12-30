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

## How much more could ordering alone save?

**Under the measured job lengths, less than 0.20 seconds in each priority run.** Assume each of the 75 jobs must run once, occupies one of four workers, and takes the duration observed in that particular run. Let W be the sum of those durations, L the longest and D the elapsed time inside the driver. Four workers can deliver at most 4D seconds of work, and one worker has to finish the longest job. Any schedule therefore needs at least `B = max(W/4, L)`. The time saved by a different order can be at most `D − B`. This bound does not assume the minimum is attainable.

| Priority run | Work W, s | Longest L, s | Lower bound B, s | Driver D, s | Room to save, s | Share of D |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 97.546 | 18.401 | 24.387 | 24.580 | 0.194 | 0.788% |
| 8 | 97.756 | 18.420 | 24.439 | 24.634 | 0.195 | 0.791% |
| 15 | 96.176 | 17.945 | 24.044 | 24.237 | 0.193 | 0.797% |

Each row uses the full recorded precision before rounding. The bound is conditional on unchanged job lengths. Changing contention, algorithms or the number of workers can change those lengths. The outside wall clock in the Amdahl table also includes launching the driver and receiving its output. Even allowing that overhead to disappear, the bound on the saving stays below 0.28 seconds for all three priority runs. The old four-worker order left 5.59–5.68 seconds between the driver and its own bound. The paired timing comparison above measures the improvement we actually obtained.

Recompute from [the observations](release_times.json) with Python in this directory. Each assertion compares integer nanoseconds. `gap4` is four times the upper bound on possible savings.

```python
import json
from pathlib import Path

runs = json.loads(Path("release_times.json").read_text(encoding="utf8"))["runs"]
seen = []
for i, run in enumerate(runs, 1):
    if run["condition"] != 4:
        continue
    t, d, w = run["times_ns"], run["driver_ns"], run["wall_ns"]
    assert len(t) == 75 and 0 < min(t) <= max(t) <= d <= w
    bound4 = max(sum(t), 4 * max(t))
    gap4 = 4 * d - bound4
    assert 0 <= gap4 < 4 * 200_000_000
    assert 1000 * gap4 < 8 * (4 * d)
    assert 4 * w - bound4 < 4 * 280_000_000
    print(i, bound4 / 4e9, gap4 / 4e9, 100 * gap4 / (4 * d))
    seen.append(i)
assert seen == [2, 8, 15]
```

The [19-task research schedule](speedreview/README.md) has a different lower bound and its own seven-stage construction. This timing calculation says nothing about how long it takes researchers to find or release new data.

## What was measured

The test used the full anonymous [source download](https://github.com/beta-cygnus/uveitis-research/tree/cd9708785167f8d4fb99a401c5e9d431dc63ed92) on one shared machine with Python 3.12.14 and Node v24.15.0. Its 1,191 files were checked against the Git archive and again after execution. One warm-up preceded 15 timed runs. All 1,125 command observations completed, including the offline Waves browser check in every run. Wall time includes launching the driver and collecting results. The machine was not reserved exclusively. Three repetitions per condition describe local variation only.

The [earlier 56-command queue](Queue.md) achieved 3.12× on its own revision. This larger workload adds browser and verification tasks. A difference in speedup across revisions cannot isolate the effect of the change in order. The additional Peak worksheet and independent subdivision checks, downloads, earlier suites, publication, literature work and data access are outside this timed comparison. These ratios must not be multiplied.

## Reproduce

Run `python -B -S measure_release.py` here to verify the record. The ordered names index each run's durations. Condition 0 means four workers with later checks appended. The checker verifies four runner and plan hashes, all conditions and command names. For a new experiment use the exact commit above with the [local dependencies](Checks.md). From its limits directory run the following command, saving standard output separately. The argument labels the record. It does not select or verify a checkout.

```
python -B -S measure_release.py --measure cd9708785167f8d4fb99a401c5e9d431dc63ed92
```
