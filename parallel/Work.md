# Four workers were fastest on both local verification queues

**Use four local workers for verification on this machine.** The 109-command run fell from 45.29 to 13.82 seconds. That is a **3.28× speedup**, 81.95% parallel efficiency and 69.5% less wall time. Moving from three to four saved 2.63 seconds, about 16%. These tests cover up to four workers on this host.

[Protocol fixed before timing](https://github.com/beta-cygnus/uveitis-research/blob/710c6257f8be37737e2604f0d382d503e6db5f15/parallel/Expansion.md) · [Original 69-command run](README.md) · [New log](expanded.json) · [Per-run overlap](load.csv)

## A transfer test of Amdahl’s law

For fixed work and effective serial fraction f, the model gives T(n) = T(1) × [f + (1 − f)/n] and speedup T(1)/T(n). The first experiment estimated f = 0.035756 from one- and two-worker medians. We froze that value for 40 extra commands and used only the new serial median to predict the other times. Error is (prediction − observation) / observation.

| Workers | Median, s | Observed range, s | Speedup | Efficiency | Forecast, s | Error |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 45.2855 | 36.92–52.42 | 1.000× | 100% | Input | — |
| 2 | 24.1639 | 19.31–27.84 | 1.874× | 93.70% | 23.4524 | −2.94% |
| 3 | 16.4487 | 16.30–16.58 | 2.753× | 91.77% | 16.1747 | −1.67% |
| 4 | 13.8153 | 11.72–15.68 | 3.278× | 81.95% | 12.5358 | −9.26% |

All median forecasts passed the 10% tolerance. Only **two of four** blocks passed at four workers. Within-block speedups at four ranged from 3.031× to 3.606×. Four won in every block. Times drifted during the run on this shared machine. The data do not establish a universal fraction.

**Refit just the 1- and 2-worker points.** Solving for f gives 2 × 24.1638995 / 45.28551185 − 1 = **0.067180**. This predicts 17.1234 s at three workers (+4.10%) and 13.6031 s at four (−1.54%). Process startup, contention and scheduling affect the estimate. The old 69-command queue gave 3.596× at four. A [smaller simulation batch](../replay/README.md) missed its four-worker forecast by 48.22%.

## Did the workers overlap?

The process timer spans worker entry through output checking. We sweep all job starts and ends, finish first on ties and sum duration at each concurrency. Occupancy is the sum of occupied slot times divided by worker count times elapsed time. At four, median occupancy was **99.22%**. All four slots were simultaneously occupied for a median **98.78%** of elapsed time. The original run had 99.71% and 99.28% respectively. Both figures include waiting for subprocesses and measure queue overlap. CPU use and speedup efficiency are different quantities.

A two-worker warm-up and four balanced orders produced 17 complete runs, **1,853 command executions**. All runs checked 201 unit tests plus outputs. The orders 1243, 2314, 3421 and 4132 balance position and pairwise predecessors. The experiment took 415.43 seconds including warm-up and logging. Measurements exclude browser and network checks. Later additions have their own verification outside these historical timing claims.

## Four research assignments

The [task graph](../TASKS.md) tracks animal sources, imaging and control archives, paired outcomes and independent verification, and integration with modeling. The lead is one of the four available agents and can supervise a local timing run during independent work.

All four assignments were open by approximately 06:12 UTC on 28 December 2026, before the first handoffs around 06:22–06:24 UTC. The first benchmark ran from 06:17:53 to 06:23:36 UTC. Later work combined separately transcribed panels, two algorithms for eye bounds, source-specific checks and release review. This documents overlapping assignments. We did not measure continuously active agent seconds or reproduce the same discoveries serially. **No numerical research speedup is identified.**

The external bottleneck is access to linked original grades, visibility records and trace review. Internally, establishing valid joins precedes interpretation and release. The [review selection analysis](../bridge/Possible.md) tests a separate opportunity to save reading effort. Local computation suffices.

## Replay

Run `python -B parallel/efficiency.py` to check both logs, every execution interval, the design, outcomes and the derived CSV. For fresh timing, extract [the exact snapshot](https://github.com/beta-cygnus/uveitis-research/tree/b8f429454ae407e5dfec1067aa444353f59a32bb) with its original LF bytes, no version-control directory and no added files. Point to the 401-file repository directory. From the current checkout run `python -B -S parallel/expand.py PATH_TO_SNAPSHOT NEW_LOG.json`. The script checks the file digest before loading the snapshot verifier. Neither ordinary verification nor the replay retimes the experiment.
