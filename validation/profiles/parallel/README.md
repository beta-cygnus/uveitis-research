# Is it worth parallelizing this profile check?

**Four workers saved 81 ms on a complete batch. Two workers took longer than one.** A direct serial run remains inexpensive for an occasional recheck. These results give little reason to provision extra infrastructure for this workload.

| Workers | Median elapsed | Shortest to longest | Speedup relative to one |
|---:|---:|---:|---:|
| 1 | 440.3 ms | 381.9–529.8 ms | 1.000× |
| 2 | 495.1 ms | 479.9–524.9 ms | 0.889× |
| 4 | 359.7 ms | 352.3–381.7 ms | 1.224× |

The [fixed protocol](Plan.md) covers 80 profile pairs, 240 input scenarios, 240 fixed-scale minima and 960 gain sets per batch, including a second exact implementation and a curve check. Repeated comparisons use five animals in the [published rabbit control](../Control.md). The [18 timed batches](times.json) produced one common result digest. The machine ran CPython 3.12.14 on Windows with 16 logical CPUs reported. Times include reading the data, creating and closing worker pools, gathering the results and calculating their digest. They exclude launching the coordinator.

**The Amdahl prediction missed.** Fitting the one- and two-worker medians gives an effective serial fraction of 1.249, outside the model's admissible range. Its unadjusted formula forecasts 522.5 ms at four workers, 45.3% above the held-out median. The tolerance was 10%. Four workers saved 135.4 ms against two, yet took 249.6 ms more than the 110.1 ms ideal of dividing serial time by four. Worker startup, data transfer and machine load may all matter. The test cannot apportion those costs.

As a descriptive follow-up, four workers were fastest within each of the six run orders. Their savings over one ranged from 15.2 to 157.4 ms. Each adjacent triple of runs in the log is one block. This timing comparison covers a specific Python verification batch. Results for a browser calculation, a persistent worker pool or a larger data set could differ.

## Reproduce offline

From this directory with Python 3.11 or later and its standard library, run the first command to check the log, medians, speedups and forecast. The second also reruns the serial computation and checks its digest. The last starts an optional full timing trial and requires an unused file name.

~~~text
python -B -S batch.py
python -B -S batch.py --replay
python -B -S batch.py --run local-trial.json
~~~

Use `--log local-trial.json` to check a new trial. The log binds the protocol, driver, input and both methods by SHA-256 over UTF-8 text with normalized newlines. A changed source requires a new trial. The digest checks consistency and does not authenticate hardware or timing.
