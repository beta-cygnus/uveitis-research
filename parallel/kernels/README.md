# Four workers ran the same 152 checks 3.12 times as fast

On this host the median fell from **58.52 seconds to 18.79 seconds**, saving 67.9%. Four workers finished first in all four balanced blocks. The Amdahl model fitted to the one- and two-worker medians **missed both held-out times**. Use the measured times to plan local replays. See the [separate proof for equal-duration research tasks](../Graph.md).

[Plan before timing](https://github.com/beta-cygnus/uveitis-research/blob/843384548eb225cfb5515c33370971daec12f724/parallel/kernels/PLAN.md) · [Raw timings](metrics.json) · [Independent arithmetic check](audit.py) · [Exact solver](Exact.md) · [Path search](Paths.md) · [Follow-up on job order](Order.md)

## Did the changes save time at four workers?

**Yes.** We used the same [522-file frozen workload R](https://github.com/beta-cygnus/uveitis-research/tree/843384548eb225cfb5515c33370971daec12f724) and a copy C differing in two files taken from [the subsequent commit](https://github.com/beta-cygnus/uveitis-research/commit/78e3fa5a51ac3e1f413a1f5165934e20ef77ce83). Both used the original order A, the original inputs and the original 152 commands. The complete ordered witnesses and five result tables also matched. The two changes were adopted together.

| Pair | Order | R, seconds | C, seconds | Within-pair saving |
|---:|---|---:|---:|---:|
| 1 | RC | 21.17594 | 19.35750 | 8.59% |
| 2 | CR | 21.95124 | 18.57213 | 15.39% |
| 3 | CR | 21.86105 | 19.24753 | 11.96% |
| 4 | RC | 22.38390 | 19.14898 | 14.45% |

The median within-pair reduction was **13.20%**, with 11.52% for RC and 13.67% for CR. This met all three adoption requirements. The separate wall-time medians in this phase were 21.91 and 19.20 seconds. Across these four pairs, the three affected commands saved 46.98 occupied slot-seconds. The other 149 together used an extra 1.20. These elapsed job durations overlap. They cannot be added to the wall saving.

## What did Amdahl’s law predict?

Use the **separate worker-count phase** on C, with the original order A. For fixed work the model is T(n) = T(1) × [f + (1 − f)/n]. Fit f = 2 T(2)/T(1) − 1 = **0.201557**. For example, this fit predicts 23.48 s at four workers. Observed speedup is T(1)/T(n) and efficiency is that ratio divided by n. Error is (forecast − observed)/observed.

| Workers | Median s | Range s | Speedup | Efficiency | Occupied slots | Forecast s | Error |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 58.51880 | 57.30–60.38 | 1.000× | 100% | 99.99% | Fit | — |
| 2 | 35.15684 | 34.72–36.09 | 1.665× | 83.23% | 97.13% | Fit | — |
| 3 | 23.60573 | 23.24–23.97 | 2.479× | 82.63% | 96.13% | 27.36952 | +15.94% |
| 4 | 18.78603 | 18.45–19.22 | 3.115× | 77.88% | 94.73% | 23.47586 | +24.96% |

The four-worker gain over three workers was 20.4%. The fit exceeded the ±10% tolerance for both forecasts. An effective fraction fitted on two worker counts is a poor forecast here. These checks measure verification processes, including wait time. They do not measure the speed of independent discoveries, CPU utilization or throughput on another host.

### Why the extrapolation missed

Let J be the sum of measured job durations and U = nT − J be unoccupied slot time. Under the fitted model the predicted nT is linear in n, extrapolating the increase from one to two workers at every extra worker. We can separate the arithmetic error by applying that extrapolation to J and U and dividing each residual by n. To retain the exact identity at each median, average the **same two central wall-time runs** for J and U.

| Workers | Occupied slot-seconds J | Unoccupied U | Job-duration part of miss, s | Idle part, s |
|---:|---:|---:|---:|---:|
| 1 | 58.515 | 0.004 | — | — |
| 2 | 68.004 | 2.310 | — | — |
| 3 | 68.071 | 2.746 | 3.140 | 0.623 |
| 4 | 71.184 | 3.960 | 3.949 | 0.740 |

Occupied time rose by 9.49 slot-seconds from one to two workers and by only 3.18 more from two to four. Changes in job durations account arithmetically for 83.44% and 84.21% of the two misses. The rest is almost entirely unused capacity after the last task starts. The data cannot distinguish hardware, operating system, background activity and application effects. This decomposition is exploratory. As in the [137-command study](../schedule/Results.md), the machine was shared.

## Reproduce the result

The original trial took about 748 seconds from the two warm-ups through four matched pairs and four position-balanced blocks. All 26 runs passed. Each ran 140 Python checks, eight additional Node-dependent checks and four browser checks, including 234 unit tests. This gives 3,952 commands and 6,084 unit-test executions on Windows with Python 3.12.14, Node 24.15.0, Playwright 1.62.1 and Chromium 159.0.8154.113. Later checks in the release do not enter these denominators.

```text
python -B -S parallel/kernels/experiment.py check parallel/kernels/metrics.json
python -B -S parallel/kernels/audit.py
```

For a clean copy R, extract [the frozen GitHub archive](https://github.com/beta-cygnus/uveitis-research/archive/843384548eb225cfb5515c33370971daec12f724.zip) without modifying line endings. Make a separate copy C and replace **only** [model/exact.py](https://raw.githubusercontent.com/beta-cygnus/uveitis-research/78e3fa5a51ac3e1f413a1f5165934e20ef77ce83/model/exact.py) and [proof/proof.py](https://raw.githubusercontent.com/beta-cygnus/uveitis-research/78e3fa5a51ac3e1f413a1f5165934e20ef77ce83/proof/proof.py) with the linked versions. Use trusted directories. These commands execute project code from both folders.

```text
python -B -S parallel/kernels/compare.py R C
python -B -S parallel/kernels/experiment.py check parallel/kernels/metrics.json --roots R C
python -B -S parallel/kernels/experiment.py run NEW_LOG.json --roots R C
```

The last command is optional and requires the original browser dependencies. It writes a fresh log outside the two trees. The bundled audit checks the original log and source hashes. Normal verification does not retime the work.
