# H2 • Timing plan

Written before any timing in this experiment. The target is turnaround for one repeatable numerical batch. Faster computation cannot establish scientific accuracy or predict how quickly people or research agents finish.

## Fixed work

Use a trusted, read-only copy of the [published scenarios](../model/simulate.py), their [reference output](../model/mc.csv) and dependencies. One trial runs all eight original `--case` commands in order of submission 0–7, each in a fresh Python process. Each simulates 10,000 worlds with a fixed seed and checks nine metrics against its stored rows. Reject any trial with a missing or failed case. Never change the worlds, case order, references or calculation depending on worker count.

Use Python 3.12, standard library only. Set common numerical library thread limits to 1 and use one coordinator with at most four child processes. The script uses a thread pool to wait on child commands. Count worker-pool creation through final validation and shutdown with a monotonic wall clock. Include child startup, imports, source reads, calculation and reference checks. Do not sum concurrent command times to measure elapsed time. Keep file fingerprinting outside trials. Also record total batch wall time including a warm-up.

## Design and decision

Run one untallied two-worker warm-up of all eight cases. Then run these consecutive blocks without discarding slow trials.

| Block | First | Second | Third |
|---|---:|---:|---:|
| 1 | 1 | 2 | 4 |
| 2 | 2 | 4 | 1 |
| 3 | 4 | 1 | 2 |
| 4 | 4 | 2 | 1 |
| 5 | 2 | 1 | 4 |
| 6 | 1 | 4 | 2 |

The six orderings balance position and order within blocks. Use each worker count's median wall time across six blocks, and report the range. Use only medians T1 and T2 to fit Amdahl's effective serial fraction `f = 2 T2/T1 − 1`. Predict the held-out four-worker time `T1 × (f + (1−f)/4)`. Retain the raw fraction and flag any value outside [0,1] as an invalid physical fit. Four-worker trials are interleaved for temporal balance and excluded from fitting. No refitting, clipping or model selection after observing them.

Report speedup T1/Tn, efficiency (T1/Tn)/n, observed four-worker time, signed prediction error (predicted − observed)/observed, and per-block paired speedup ranges. Call the model an adequate planning approximation for this batch only if f is valid and absolute error is at most 10%. For turnaround alone, recommend the fewest tested workers within 10% of the fastest observed median. These are engineering thresholds chosen in advance. For contended use, compare incremental speed to concurrency and leave headroom.

This targets an already shardable batch, including scheduling effects. It does not estimate a true serial code fraction. The desktop is shared and no affinity, frequency or other activity is controlled. Report all completed trials with no statistical independence assumption. The single-worker baseline serially executes the same eight child commands, which has different overhead from the published one-process all-case mode.
