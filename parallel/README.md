# Four workers cut the verification queue from 29.45 to 8.19 seconds

**Use four local workers when the computer is available.** Running the same 69 checks on four workers saved 72.2% of the median wall time. A second worker captured most of the absolute time savings. Spending more effort on dispatch order has little payoff here. This benchmark cannot tell us how fast investigators or agents discover a dataset.

[A larger test](Work.md) added 40 commands and a three-worker comparison. Four remained fastest, with a smaller 3.28× gain.

## A held-out check of Amdahl’s law

The [plan committed before timing](https://github.com/beta-cygnus/uveitis-research/blob/f59681ebdfe29cb555f9a0724db13a988c177e74/validation/PLAN.md) fixed the [release](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28), 69-command Python queue, six permutations and a ±10% tolerance. Each run checked 148 unit tests plus numerical and example commands. The same 69 results passed in the warm-up and every trial, **1,311 command executions**. The complete experiment took 343.31 seconds including the warm-up. The calculations use nanoseconds in the [log](observed.json).

| Workers | Median seconds | Observed range | Median-based speedup | Efficiency | Within-block speedup range |
|---:|---:|---:|---:|---:|---:|
| 1 | 29.4471 | 28.3301–30.5424 | 1.000× | 100% | 1.000–1.000× |
| 2 | 15.2500 | 14.9842–21.6157 | 1.931× | 96.55% | 1.377–2.014× |
| 4 | 8.1893 | 7.8576–11.2423 | 3.596× | 89.90% | 2.717–3.635× |

For a fixed amount of work and a constant effective serial fraction `f`, Amdahl’s model gives `T(n) = T1 × [f + (1 − f)/n]`. Fitting only the one- and two-worker medians yields `f = 2 × T2/T1 − 1 = 0.035756`. At four workers the model predicts `(3 × T2 − T1)/2 = 8.1515 s`. Compared with the held-out 8.1893 seconds, the signed error is **−0.46%**. This passes the predeclared median check. The four-worker effective residual, `(4 × T4/T1 − 1)/3`, is 3.75%. Both fractions include overhead and contention. Neither identifies a fraction of inherently serial research.

### Why the median is only part of the result

The host was shared with ongoing research and verification. No slow trial was discarded. The 10% tolerance holds individually in only **three of six** blocks. In block 3, the two-worker run was slightly faster than half of the serial run, producing a negative fitted fraction for that block. This unphysical fit was retained in the diagnostic. The [prior eight-simulation batch](../replay/README.md) also missed its four-worker forecast by 48.22%. Treat the queue median as empirical guidance on this machine. It is unsafe to infer a universal serial fraction or extrapolate to a larger cluster.

| Order | 1 worker (s) | 2 workers (s) | 4 workers (s) | Forecast (s) | Error |
|---|---:|---:|---:|---:|---:|
| 1, 2, 4 | 29.5417 | 15.3335 | 8.2560 | 8.2294 | −0.32% |
| 1, 4, 2 | 29.3524 | 15.0952 | 8.1226 | 7.9665 | −1.92% |
| 2, 1, 4 | 30.5424 | 15.1665 | 11.2423 | 7.4785 | −33.48% |
| 2, 4, 1 | 29.7641 | 21.6157 | 10.6079 | 17.5415 | +65.36% |
| 4, 1, 2 | 28.5647 | 14.9842 | 7.8576 | 8.1939 | +4.28% |
| 4, 2, 1 | 28.3301 | 15.3399 | 7.8774 | 8.8448 | +12.28% |

## Can the queue run faster?

Assuming constant job costs equal to their individual serial medians, any four-worker schedule takes at least the larger of the longest job (6.0169 s for `model/exact.py`) and total work divided by four (7.2574 s). Simulating the actual queue gives 7.2878 s. Longest-first gives 7.2817 s, **0.084% shorter**. That is below the 5% trigger for a new timing experiment. The simulation excludes contention. Its values are estimates. Optimizing this order or buying more infrastructure has low priority while the research depends on additional eye records.

## Replay

Run from the repository root with Python 3.11+ and its standard library.

```text
python -B -S parallel/check.py
python -B -S parallel/test_bench.py
```

For a new measurement, extract the unmodified [full release ZIP](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28/Bristol-Same-Eye.zip) separately. Point the first argument at the folder containing its 256 files, including the manifest. The script verifies the exact tree before running its trusted verifier. The second argument must be a new path outside that folder.

```text
python -B -S parallel/bench.py path/to/uveitis-research local-run.json
python -B -S parallel/check.py local-run.json
```

The log stores each job as start and finish nanoseconds from run start and unit-test count, in inventory order. The [runner](bench.py) uses the frozen verifier’s command list, environment, subprocess calls and pass criteria. Each child is a fresh Python process. A single coordinator dispatches work. The clock includes launch, result checks, shutdown and joining. Network, fingerprints, warm-up and log writes are excluded from trial medians. The checker verifies the chronology, concurrency limit, run ordering and per-command counts. It does not attest to private machine state. The original measurement used Python 3.12.14 on Windows.
