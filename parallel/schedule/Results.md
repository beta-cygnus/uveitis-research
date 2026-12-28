# Full validation including browsers

**Four workers had the fastest median of the four tested.** A fixed 137-command queue took 55.50 s with one worker and 18.84 s with four, a 2.946× speedup or 66.1% less time. These two numbers use the same staggered order B. A separate paired test compared that order with the original A. Order B saved 4.15% by paired median, below the 5% adoption rule. We kept order A and set four as the default number of local workers. Use `--jobs 1`, `2` or `3` on constrained hosts.

[Protocol published before measurement](https://github.com/beta-cygnus/uveitis-research/blob/617c0eb730eec4f3e9a6e28036541a495eeebd8d/parallel/schedule/PLAN.md) · [Frozen public snapshot](https://github.com/beta-cygnus/uveitis-research/tree/204b2798c9413e837ea9f623b164f9003460fd8d) · [Full timings](fullqueue.json) · [Independent timing and occupancy check](audit/README.md) · [Earlier 109-command experiment](../Work.md)

## What Amdahl’s law predicted

For fixed work, T(n) = T(1) × [f + (1 − f)/n]. The effective serial fraction estimated from one- and two-worker medians was f = 2T(2)/T(1) − 1 = **0.132694**. We held back the three- and four-worker times from that fit. Error is (forecast − measured) / measured.

| Workers | Median seconds | Observed range | Speedup | Efficiency | Forecast | Signed error |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 55.5029 | 51.70–57.40 | 1.000× | 100% | Fit | — |
| 2 | 31.4339 | 26.42–36.43 | 1.766× | 88.29% | Fit | — |
| 3 | 20.9579 | 18.21–23.92 | 2.648× | 88.28% | 23.4109 | +11.70% |
| 4 | 18.8400 | 14.00–18.86 | 2.946× | 73.65% | 19.3994 | +2.97% |

The four-worker forecast passed the ±10% criterion. The three-worker forecast missed. Four workers won three blocks and three workers won the second. Median occupied slot time was 99.77% at four on B, including subprocess waits but excluding browser-lock waits. All four jobs were simultaneously active about 99.6% of the time. Process contention and the shared machine's changing speed matter. For example, two-worker times moved from about 26.5 s to 36.4 s. A constant f is an approximation to this host and workload. It does not guarantee linear speedup or predict the rate of research discoveries.

## Did rescheduling clear the adoption threshold?

| Pair | First order | Original A (s) | Staggered B (s) | Reduction |
|---:|---|---:|---:|---:|
| 1 | A | 19.6756 | 18.8687 | 4.10% |
| 2 | B | 19.6862 | 18.7070 | 4.97% |
| 3 | B | 19.7102 | 18.8841 | 4.19% |
| 4 | A | 19.6714 | 18.9455 | 3.69% |

All four comparisons favored B. The reduction was 3.90% when A ran first and 4.58% when B ran first. Median original time was 19.6809 s versus 18.8764 s staggered in this phase. A small gain does not clear the prespecified maintenance threshold. A was tested only at four workers in this phase. Do not mix these timings with a different worker count in the first phase.

## Reproduce the arithmetic

The 477-file snapshot has 128 Python-only commands, six further Node-based commands and three local browser checks. One warm-up, four position-balanced blocks and four two-order comparisons completed in about 681 s including setup between runs. All 25 runs passed 137 commands and 214 unit tests, for **3,425 executions**. Further changes to the suite have their own checks. The timing sample remains fixed.

```text
python -B -S parallel/schedule/test_schedule.py
python -B -S parallel/schedule/schedule.py check parallel/schedule/fullqueue.json
```

To check the exact files append `--root PATH` to the second command. Use the unmodified directory inside the GitHub ZIP for the [frozen commit](https://github.com/beta-cygnus/uveitis-research/archive/204b2798c9413e837ea9f623b164f9003460fd8d.zip). See the [plan](PLAN.md) for a fresh timing experiment. Normal replay never retimes a queue.
