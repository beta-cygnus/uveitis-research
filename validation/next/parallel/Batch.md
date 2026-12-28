# How long does one complete verification take?

**Four jobs saved 6.88 seconds per local verification at the median.** On this Windows system the suite ran in 3.81 seconds with four concurrent jobs and 10.69 seconds with one. Both settings completed all 48 commands in all three rounds. These elapsed times measure this [offline suite](../replay.py) with Node.js and the in-memory HTML comparison. They exclude the browser session, data acquisition and time to investigate the research questions.

[Timing plan](Batch-plan.md) · [Recorded timings and command list](batch.json) · [Verification code](batch.py)

| Round | First limit tried | One job, s | Four jobs, s | Time ratio |
|---|---:|---:|---:|---:|
| 1 | 1 | 10.7651 | 3.8123 | 2.824× |
| 2 | 4 | 9.7818 | 3.4482 | 2.837× |
| 3 | 1 | 10.6939 | 4.0688 | 2.628× |
| Medians | | 10.6939 | 3.8123 | 2.805× |

The last ratio divides the two medians. Four jobs reduced elapsed time by 64.35%. Perfectly divisible work with zero overhead would take 2.6735 seconds at four jobs, about 1.14 seconds less than observed. The [660-case benchmark](README.md) measures a single kernel with different startup and scheduling costs. Its serial fraction cannot predict this result.

A separate pass timed each command once, in sequence. The largest was [clinical.py](../repositories/clinical.py) at 2.06 seconds, 16.4% of the 12.56-second diagnostic total. Next were [session.py](../pig/session/session.py) at 1.04 seconds and [bench.py](bench.py) at 0.89 seconds. This last command checks stored data and recomputes the solver digest. The diagnostic total exceeded every one-job trial. Background load, caching and order may matter. Each command includes process startup, whose individual contribution is unknown.

The command set was timed with the six-view page before the final wording, JSON context label and seven-worker schedule check were added. The stored digest identifies that version. File generation, graph updates and software changes can shift future times.

## Check or repeat

Run `python -B -S batch.py` here for the stored order, success, duration, integrity and summary checks. Use `python -B -S batch.py --record NEW.json` from the full project for a new trial with Node on PATH and the same runner version. The script checks the list, command source files and offline page for changes during the trial. The log records the aggregate success output and timing of each suite run, without retaining subcommand outputs or machine paths.

This local trial used Python 3.12.14 and Node v24.15.0. The six trials plus the diagnostic took under a minute. One and four jobs were the only settings tested. The comparison cannot establish an optimum on another machine, evaluate cloud costs or predict agent throughput.
