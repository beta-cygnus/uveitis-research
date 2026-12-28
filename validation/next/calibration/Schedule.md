# How much faster can this work go?

**Use four local workers for repeated calculations.** On the Shayan grid, median elapsed time dropped from 1,469.89 to 436.40 ms with a reused pool. That is **3.37×**. Starting fresh gave **2.43×**. Amdahl’s zero-overhead prediction was 3.95×. A single serial run takes about 1.5 seconds, so renting infrastructure for this calculation would save very little time.

[Current task graph](../../../Calibration.svg) · [Task list](../../../TASKS.md) · [Dependencies](../../../tasks.csv) · [Prediction before comparisons](https://github.com/beta-cygnus/uveitis-research/commit/328d04d9f938e26bc38a6c8163edc382114ea4f7) · [Timings](times.csv) · [Timing plan](TimingPlan.md)

## Actual speed on the new calculation

We divided 5,376 settings into 32 jobs. Each job keeps a full series, digitization, sign, pixel allowance and baseline ordering together to reuse earlier fits. Every timing covers reconstruction of all 448 grid rows, exact checks of the 78 positive certificates and the final comparison and digest. It excludes the optional search for new assignments and the second, independently written verifier. Four paired rounds per condition used the same inputs and returned the same result. The one-worker calculation always ran directly in the parent process.

| Workers | Amdahl ideal | Fresh ms | Fresh speed | Reused ms | Reused speed |
|---:|---:|---:|---:|---:|---:|
| 1 | 1.000× | 1,474.48 | 1.000× | 1,469.89 | 1.000× |
| 2 | 1.992× | 951.10 | 1.550× | 785.96 | 1.870× |
| 3 | 2.976× | 706.62 | 2.087× | 543.83 | 2.703× |
| 4 | 3.951× | 606.36 | 2.432× | 436.40 | 3.368× |

Startup, shutdown and a preparation pass are outside the reused measurements. Calibration runs ranged from approximately 1.5 to 2.2 seconds, so each comparison uses the serial median from its own condition. The [five calibration passes](forecast.json) measured median serial fraction **s = 0.00409758** for loading and final checks. With p workers, perfect division of the remaining work would give

```
T(p) / T(1) = s + (1−s)/p
S(4) = 1 / (0.00409758 + 0.99590242/4) ≈ 3.9514
```

Four workers were fastest in every round. Paired speedups ranged from 2.367× to 2.544× fresh and 3.334× to 3.412× reused. Compared with the ideal, reuse at four workers took about 64 ms extra and fresh launch about 233 ms extra. These differences combine scheduling, uneven jobs, system activity and startup. The comparisons do not isolate those costs. They do not measure the productivity of research agents.

For context, the separate [660-case solver](../parallel/README.md) gave 1.49× fresh and 3.11× reused. The [48-command archive check](../parallel/Batch.md) gave 2.81×. Each applies to its own workload.

## How the tasks limit parallel work

The [schedule checker](schedule.py) reads the live task file, verifies the new arrows against the diagram and computes the minimum makespan over reachable sets of completed tasks. For a set F, every ready task has all its prerequisites in F. Consider each subset B of ready tasks with size equal to the smaller of p and the ready count. The optimal remaining length is zero when all tasks are complete and otherwise 1 + min length(F ∪ B). This is exact for equal one-stage tasks on interchangeable workers. If a worker idles while a task is ready, moving the task forward cannot delay another task.

| Workers | Archive tasks | Recording tasks | All 29 stages | Speedup over one |
|---:|---:|---:|---:|---:|
| 1 | 20 | 9 | 29 | 1.00× |
| 2 | 11 | 6 | 17 | 1.71× |
| 3 | 9 | 5 | 14 | 2.07× |
| 4 | 7 | 5 | 12 | 2.42× |
| 5 | 7 | 5 | 12 | 2.42× |
| 6 | 7 | 5 | 12 | 2.42× |
| 7 | 6 | 5 | 11 | 2.64× |

There are **46 arrows** inside the 29-task review. W7, the prerequisite of N01, was complete before it began. All archive paths end at N14. The extension starts after N14 and has a chain of five tasks, K01 → K03 → K06 → K07 → K09. The [archive proof](../parallel/Schedule.md) needs seven stages at four workers. The combined lower bound of twelve is attained below. One line is one stage.

```text
N01
N05 N06 N07 N15
N09 N16 N17 N19
N08 N10 N18 N20
N02 N03 N04 N11
N12 N13
N14
K01
K02 K03 K04 K05
K06 K08
K07
K09
```

The four parallel branches cover measurement, search, independent data and fit verification. Three workers can already attain five steps for this extension by moving K04 alongside K06 and K08. The fourth worker lets the evidence and verification work start together and accelerates the numerical sweep. The model does not assume constant busyness. No number of workers creates missing observations. The three [external requirements](../../PLAN.md) are outside this calculation.

## Reproduce

Run in this directory with Python 3.12. `python -B -S schedule.py` recomputes the optimum. `python -B -S timing.py` verifies the timing table and repeats the serial science check. `python -B -S timing.py --jobs 4` runs the same check with fresh workers. To benchmark another machine, create an empty directory, use `--calibrate --directory PATH` and then `--compare --directory PATH`. Existing timing files are protected against replacement.
