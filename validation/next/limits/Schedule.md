# Which part of the work speeds up?

**Four local workers were fastest.** Reused workers took 434 ms per checked allocation run against 1,285 ms serially, a **2.96×** speedup. Including process startup and shutdown gave **1.81×**. These measurements cover the [original 24-batch allocation calculation](alloc.py). They do not time evidence discovery or the later two-wave simulation. The rerun takes less than two seconds locally. No cloud deployment is needed.

[Timing plan before the comparison](https://github.com/beta-cygnus/uveitis-research/blob/b021a169be10ab3a631963c74814f75d174ec6ab/validation/next/limits/Timing.md) · [Raw timings and file digests](times.json) · [Task graph](../../../TASKS.md) · [Source for the dependencies](../../../tasks.csv)

## Amdahl calculation and its limits

For a fraction s of serial work and p workers, ideal speedup is `1 / [s + (1−s)/p]`. Timed preparation and final assembly with output checks gave a nominal serial fraction **0.003956**. Equal division with zero extra overhead would predict 3.953× with four workers. That is an optimistic reference. It leaves out load imbalance, process coordination and work repeated by different workers.

| Workers | Ideal | Warm median ms | Warm range ms | Observed speedup | Efficiency |
|---:|---:|---:|---:|---:|---:|
| 1 | 1.000 | 1,285.1 | 1,100–1,647 | 1.000× | 100% |
| 2 | 1.992 | 804.6 | 790–820 | 1.597× | 79.9% |
| 3 | 2.976 | 511.3 | 495–520 | 2.514× | 83.8% |
| 4 | 3.953 | 434.3 | 430–439 | 2.959× | 74.0% |

**The two-worker prediction missed.** Fitting an effective serial fraction from one and two workers gives `2 T₂/T₁ − 1 = 0.2522`. It predicts 564.4 ms at four workers. This is 30.0% above the observed median using the observation as denominator. A constant fraction does not capture all overhead here. Four rounds per warm condition and two per fresh condition support only a local comparison. Fresh one and four worker medians were 1,116.1 and 615.9 ms. Both regimes selected four under the 5% rule.

## Exact scheduling result for the current work

With one equally long task per slot and K09 already complete, the path U01 → U03 → U07 → U13 → U15 → U09 → U12 requires seven stages. This allocation respects every dependency, so it **attains that lower bound**.

| Stage | Slot 1 | Slot 2 | Slot 3 | Slot 4 |
|---|---|---|---|---|
| 1 | U01 | | | |
| 2 | U03 | U05 | U06 | U02 |
| 3 | U07 | U08 | U14 | U17 |
| 4 | U13 | U18 | U04 | U19 |
| 5 | U15 | U16 | U11 | |
| 6 | U09 | U10 | | |
| 7 | U12 | | | |

An exhaustive breadth-first search over completed-task sets gives **19, 11, 8 and 7** stages for one through four slots. A fifth slot cannot shorten the path. In this equal-duration model four slots give 19/7 = **2.71×** the serial rate. This is a feasible schedule for the expanded graph. The graph was updated as new questions arose. It is not an elapsed-time reconstruction. The four research roles worked concurrently on sourcing, Bristol applicability, independent numerical checks and integration. There is no controlled serial equivalent of the research effort.

Run `python -B -S schedule.py` here to verify all 19 task nodes and 33 internal edges. `python -B -S clockwork.py` checks the timing record. Add `--measure` for a new run on the local machine. The code verifies both result tables on every observation and prints fresh JSON without replacing the original.
