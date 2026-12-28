# Four workers saved 51.63 seconds on the released verifier

**Retain four local workers.** Median wall time fell from 72.139 to 20.510 seconds on the same 166 commands. That is 3.517× speedup, 87.93% parallel efficiency and 71.57% less time. The fourth worker and the schedule change together saved another 5.79 seconds compared with three workers. Four won in every measured block and after dropping any one block. Extra cloud capacity would not address the [open evidence questions](../Readiness.md).

[Plan frozen before timing](https://github.com/beta-cygnus/uveitis-research/blob/920d62b63bf0d2a51ff2fc1cb04227ebd2078d19/parallel/release/Plan.md) · [Public ZIP tested](Receipt.md) · [Run log](times.json) · [Independent replay](check.py) · [Different question about agent schedules](../Combined.md)

## Observed performance

One warm-up at four workers took 21.140 s. The four subsequent blocks below use each worker count once in every position. All 17 runs passed 166 commands and 256 unit tests each, giving 2,822 command executions with the same complete normalized output in every run. Only the 16 measured runs enter the analysis. Durations include startup, all command checks and process exit. The trial used an unmodified download of `v2026.12.28-validation`, on Windows with Python 3.12.14, Node 24.15.0, Playwright 1.62.1 and Chromium 159.0.8154.113.

| Workers | Median s | Range s | Speedup | Efficiency | Time saved vs previous | Equivalent f |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 72.13936 | 68.905–80.493 | 1.000× | 100% | — | — |
| 2 | 39.10110 | 38.214–40.358 | 1.845× | 92.25% | 33.038 s · 45.80% | 0.08404 |
| 3 | 26.29950 | 25.396–30.221 | 2.743× | 91.43% | 12.802 s · 32.74% | 0.04685 |
| 4 | 20.51010 | 18.704–22.729 | 3.517× | 87.93% | 5.789 s · 22.01% | 0.04575 |

Speedup is the ratio of medians T₁/Tₙ. Efficiency divides this by n. The **only** configuration using the staggered browser order is four workers with the browser option. This is a measurement of the shipped program, including its scheduling choices. A separate [constant-order sweep](../kernels/README.md) gave 3.115× with the earlier 152-command workload. The [paired order experiment](../kernels/Dispatch.md) isolated an additional 5.23% saving at four on that workload. No gains are added across experiments.

| Block | Order | T₁ s | T₂ s | T₃ s | T₄ s | T₁/T₂ | T₁/T₃ | T₁/T₄ | Time saved from 3 to 4 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1243 | 74.969 | 39.586 | 25.629 | 19.656 | 1.894 | 2.925 | 3.814 | 23.31% |
| 2 | 2314 | 80.493 | 38.617 | 30.221 | 18.704 | 2.084 | 2.664 | 4.304 | 38.11% |
| 3 | 3421 | 69.309 | 38.214 | 25.396 | 22.729 | 1.814 | 2.729 | 3.049 | 10.50% |
| 4 | 4132 | 68.905 | 40.358 | 26.970 | 21.364 | 1.707 | 2.555 | 3.225 | 20.79% |

Block 2 combines the slowest serial run with the quickest four-worker run. The ratio above four illustrates variability on a shared host and the changed schedule. It does not establish repeatable superlinear scaling.

## Amdahl prediction test

For a fixed serial fraction f the model gives **Tₙ/T₁ = f + (1 − f)/n** and Sₙ = 1 / [f + (1 − f)/n]. Estimate f = 2T₂/T₁ − 1 from two timings. For any count n > 1, invert the equation to get the equivalent fraction (nTₙ/T₁ − 1)/(n − 1). Perfect fixed-f scaling requires the same value at every count. Here the values vary with concurrency. Startup, scheduling and shared-host load affect them. They cannot identify a physical serial code fraction or the fraction of research that one person must do.

Two forecasts were fixed in advance and scaled only to the new T₁. The first used f = 0.201557216 from the older sweep. The alternative used its measured ratios and the paired B/A adjustment at four. A further test uses f = 0.084043316 fitted to **this** T₁ and T₂. It holds out three and four. Each entry gives forecast seconds and signed error (forecast − observed) / observed. Apply the prespecified ±10% tolerance to each unrounded error.

| Model | Two | Three | Four | Within tolerance |
|---|---:|---:|---:|---:|
| Earlier Amdahl fit | 43.340 · +10.840% | 33.740 · +28.291% | 28.940 · +41.101% | 0/3 |
| Earlier ratios with order correction | 43.340 · +10.840% | 29.100 · +10.649% | **21.947 · +7.007%** | 1/3 |
| New Amdahl fit | Fit input | **28.088 · +6.802%** | 22.582 · +10.102% | 1/2 |

The refit missed at four by only 0.102 percentage points beyond the tolerance. Omitting one block changes the forecast verdicts. Four remains the preferred local setting in every case. This small experiment supports a setting, with insufficient evidence for a transferable scaling law. Do not extrapolate a maximum from 1/f.

| Block omitted | T₁/T₄ | Earlier Amdahl | Earlier ratios | New fit |
|---:|---:|---:|---:|---:|
| 1 | 3.244× | 1/3 | 3/3 | 2/2 |
| 2 | 3.244× | 1/3 | 3/3 | 0/2 |
| 3 | 3.814× | 0/3 | 0/3 | 1/2 |
| 4 | 3.814× | 0/3 | 0/3 | 2/2 |

## What happened in parallel

The [plan](Plan.md) was committed at 08:37:18 UTC. The run started at 08:37:36 UTC and ended at 08:48:39 UTC on 28 December 2026. During that interval the [corrected review form and specialist schedules](https://github.com/beta-cygnus/uveitis-research/commit/f413c0d7b13573c98ed16936cf31867f5919217c) were committed at 08:42:14 UTC and the [combined graph, setup costs and form tests](https://github.com/beta-cygnus/uveitis-research/commit/09b678d1e782636e8e069a8e4dfc57afb325b960) at 08:46:05 UTC. All four agent slots contributed. The timing run had its own unmodified directory. Other work continued on this shared host. These timestamps document overlapping work. There was no matched one-agent run of the literature review and no measurement of continuous agent activity.

## Replay

From the repository root use `python -B -S parallel/release/check.py` for the saved log. Run `python -B -S parallel/release/test_check.py` for the six synthetic checker tests. The replay verifies historical and plan hashes, log integrity, counts, version labels, trial order, time span and normalized output hashes. The [measurement script](measure.py) checked actual program output during each run. The replay cannot recover that output from a hash.

For a fresh trial, extract the [original full archive](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation/Bristol-Validation.zip) separately. Use the exact versions and environment in the [plan](Plan.md) with no additional files in the timed directory. From this checkout run `python -B -S parallel/release/measure.py PATH_TO_EXTRACTED_PROJECT NEW_FILE.json`, then `python -B -S parallel/release/check.py NEW_FILE.json`. The runner refuses changed release files. The corrected package adds a separate set of checks outside the timed 166 commands.
