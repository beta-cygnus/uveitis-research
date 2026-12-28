# Starting browser checks earlier saved 5.23% in the paired trial

We adopted the staggered order for **four workers with browser checks enabled**. Other modes and worker counts keep their original order. All modes preserve the displayed inventory, output order, error handling and acceptance criteria.

[Protocol published before this trial](https://github.com/beta-cygnus/uveitis-research/blob/d4ae6963f2fe5f3754b86b928adfbfc1895c1414/parallel/kernels/Order.md) · [Saved intervals](order.json) · [Dispatcher tests](test_dispatch.py) · [Earlier 137-command comparison](../schedule/Results.md)

## Why check again?

The earlier 137-command comparison found a 4.15% median saving and retained the original order. The enlarged workload has four browser checks. The new browser check finished last in all eight measured four-worker runs on [candidate C](README.md). The [fixed-duration simulation](packing.py) predicted 5.10% across those eight. Adding just 20 milliseconds to the simulated staggered order reduces its estimate to 4.99%. That narrow margin made a direct comparison worthwhile.

## Same four workers, identical 152 tasks

A submits all Python-only work, then Node-dependent work, then browser checks. B interleaves them in the [planned order](../schedule/PLAN.md) and lets only one browser check run at once. The test evaluates the two changes together. These are four new pairs on the same optimized tree. Neither the baseline nor the number of workers varies here.

| Pair | Order | Original A (s) | Staggered B (s) | (A − B)/A |
|---:|---|---:|---:|---:|
| 1 | AB | 18.42974 | 17.64064 | 4.28% |
| 2 | BA | 18.85638 | 17.85535 | 5.31% |
| 3 | BA | 18.78560 | 17.81774 | 5.15% |
| 4 | AB | 18.86218 | 17.83964 | 5.42% |

B won all four. Its median reduction was **5.2304%** with 4.8514% in AB order and 5.2304% in BA. Separate medians were 18.821 and 17.829 seconds. Median occupied slot time rose from 94.91% to 99.80%. The result clears the local engineering rule by 0.23 percentage points. No broader margin is assured. The verifier now has additional checks. Use these times only for the 152-command experiment.

The matched order comparison is separate from [the one-to-four-worker comparison](README.md). Do not divide another phase’s serial time by the B time or add the percentages saved. Both warm-ups and all eight measured runs passed, totalling 1,520 command executions and 2,340 unit-test executions.

## Check the result

```text
python -B -S parallel/kernels/packing.py
python -B -S parallel/kernels/order.py parallel/kernels/order.json
python -B -S parallel/kernels/test_dispatch.py
```

The first two check saved results. The last tests all twelve mode and worker-count combinations with a synthetic executor. For a fresh experiment on the [frozen candidate](README.md), use `python -B -S parallel/kernels/order.py NEW_LOG.json --time-candidate C` on a trusted tree with the recorded runtime versions. Keep the log outside C.
