# How fast is the two-wave simulation?

**Use four local workers and the early peak check.** The revised replay took a median **3.12 seconds** versus 11.18 seconds on one worker. That is **3.59×** with 89.7% parallel efficiency. Both implementations checked the same 144 rows of results against the reference. There is no charge for remote compute. These measurements concern local software only. The timer starts with chart inputs already imported. It covers loading controls, preparing cases, running the workers and checking the combined result.

[Original timing plan](https://github.com/beta-cygnus/uveitis-research/blob/72e47259c1f7f26387f565f27cce417685719bcc/validation/next/limits/BatchPlan.md) · [Revised timing plan](FastPlan.md) · [Original timings](batch.json) · [Paired comparison](compare.json) · [Revised timings](fast.json) · [Task schedule](Schedule.md)

## Amdahl check

For a fixed calculation on p workers the ideal speedup is `1 / (s + (1−s)/p)`. The revised program's median serial preparation and reduction divided by the one-worker median gave **s = 0.003707**. Perfect division of everything else would predict 3.956× on four workers. That is an idealized comparison, since dispatch, duplicated work, system load and imbalance consume time too.

| Workers | Original median s | Revised range s | Revised median s | Ideal | Observed | Efficiency |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 15.18 | 10.37–12.27 | 11.18 | 1.000× | 1.000× | 100% |
| 2 | 10.09 | 5.47–5.89 | 5.68 | 1.993× | 1.968× | 98.4% |
| 3 | 6.44 | 3.74–4.51 | 3.77 | 2.978× | 2.969× | 99.0% |
| 4 | 4.94 | 3.04–3.42 | 3.12 | 3.956× | 3.588× | 89.7% |

A second calculation used only the one- and two-worker medians to fit an effective serial fraction `f = 2T₂/T₁ − 1 = 0.016061`. It predicts `T₄ = T₁ [f + (1−f)/4] = 2.930 s`. The actual four-worker median was 3.116 s, a **5.97%** absolute error relative to the observation. On the original algorithm the analogous prediction was 7.545 s versus 4.936 s, a **52.85%** error. A two-point fit cannot prove scalability. Four was the smallest pool within 5% of the fastest observed median in each run.

## What changed

The peak above the pre-flash baseline is b−a. If no allowed gains can reconcile the peak changes, adjusting a shared trough cannot repair the fit. With positive final peaks, the smallest possible unnormalized difference occurs at the two opposite reciprocal-gain extremes. The [revised worker](quick.cjs) first checks this corner, then checks each smaller region for overlap with zero. It skips a region only if it misses zero by more than the numerical guard. The remaining calculation matches the [original worker](scan.cjs).

With four workers in a separate balanced comparison, the median fell from **4.687 to 2.855 seconds**, a 39.1% reduction, or 1.64×. The paired and scaling runs were conducted separately. Do not multiply median ratios across them. Both worker types checked identical full panel counts, including the separate tests. The [analytical exclusions](popreview/README.md) use another method.

The primary queue covers 6,070,680 disjoint assignments reused across 12 chart and gain settings. Wall time includes loading the controls after chart import, case construction, worker startup, calculation, shutdown, aggregation and digest checks. It excludes independent audits, web research and the adjacent-level replay. One preparation pass preceded three rounds of fresh processes per worker count. Four paired rounds compared implementations. Local readings may change with resource contention.

Run `python -B -S fast.py` here. For the saved arithmetic use `fast.py --report`, `batch.py` and `batch.py --compare`. Add `--measure` instead of `--report` to prepare new timings without changing the stored ones. This is separate from the [dependency proof](Schedule.md), where the maximum speedup from 19 equal tasks and seven stages is 2.71×.
