# H2 • How much faster is a fixed simulation batch?

**Four workers were fastest here. The Amdahl forecast failed.** A four-worker replay took 1.672 seconds at the median, 2.636 times as fast as the same eight commands in sequence. A model fitted at one and two workers predicted 2.478 seconds, **48.22% too high**. The predeclared tolerance was 10%.

For this batch on an available workstation, use four workers when turnaround matters. Two workers leave more headroom, with a median of 3.121 seconds. When capacity is shared, time the actual queue locally before allocating more workers. This result gives no reason to provision cloud compute or predict performance beyond four workers.

## Measurements

See the [timing plan](PLAN.md), [original simulations](../model/simulate.py), [model assumptions](../model/Simulation.md) and [observed log](observed.json). The experiment tested latency for repeated numerical verification on one shared desktop. It did not measure investigator productivity, research-agent throughput, inference latency or time to a discovery.

A batch verifies [nine stored metrics](../model/mc.csv) per case across eight fixed cases, each with 10,000 hypothetical worlds. These are unchanged Monte Carlo draws under sensitivity assumptions. Replaying them reproduces calculations without adding animals or evidence. All eight commands must verify in every trial.

| Workers | Median wall time (s) | Range (s) | Speedup | Efficiency | Paired speedup range |
|---:|---:|---:|---:|---:|---:|
| 1 | 4.4072 | 4.2813–5.0299 | 1.000× | 100.00% | 1.000–1.000× |
| 2 | 3.1213 | 3.0555–3.1640 | 1.412× | 70.60% | 1.364–1.646× |
| 4 | 1.6720 | 1.6491–1.6793 | 2.636× | 65.90% | 2.550–3.006× |

Speedup divides the one-worker median by each median. Efficiency divides that speedup by workers. The final column takes the range of the six within-block ratios. These descriptive ranges are not confidence intervals. The two-to-four-worker gain was 1.867×.

Python 3.12.14 ran all six permutations of the three settings. All 144 timed and eight warm-up commands passed. The 18 trials occupied 56.0402 seconds in sequence. The separate two-worker warm-up took 3.1631 seconds. The full run including orchestration took 59.2037 seconds, excluding file fingerprint checks. No trial was discarded.

## Interpretation

The parallel unit is a full case. The same eight interpreter launches, imports, simulations, exact comparisons and exits are required at every worker count. Each process executes one case with common numerical thread limits set to one. A coordinator waits for at most four children. The one-worker baseline has more launches than running `simulate.py` once with no case argument. No comparison with that different workload is claimed.

Fit only the one- and two-worker median elapsed times. Under Amdahl's model `T(n) = T1 × [f + (1 − f)/n]`, the effective serial fraction is `2 T2/T1 − 1`. The four-worker prediction simplifies to `(3 T2 − T1)/2`. Holding out the four-worker result tests that extrapolation. Two calibration points alone cannot show the model is correct.

Here `f = 0.416431` implies a limiting floor of 1.8353 seconds even with unlimited workers. **The observed four-worker median was already lower.** Treating the fitted fraction as intrinsic to the code would mislead.

**Post hoc diagnostic.** Across 48 commands per worker setting, median elapsed time per command was 0.5420, 0.7802 and 0.8153 seconds. Individual commands slowed 44% going from one to two concurrent slots and a further 4.5% from two to four. The two-worker fit absorbs that early slowdown into a fixed penalty. Median occupied fractions of the two- and four-worker slots were 99.47% and 97.78%, suggesting little time lost to empty slots. Occupancy is summed command wall duration divided by workers times batch wall duration. It includes waiting. Contention, clock rates and unrelated desktop activity cannot be separated here.

The wall clock includes worker-pool creation and shutdown, loading and checking each case. Simultaneous command durations overlap, so their sum is not elapsed time or CPU time. `case_ns` follows case order 0–7 regardless of completion order. The saved log retains every block, the separate warm-up, the total batch clock, the Python version and LF-normalized SHA-256 file fingerprints. Fingerprints check that the inputs and plan match the recorded files. They do not authenticate timings.

## Check or repeat

From the repository root use Python 3.12 with its standard library.

```sh
python -B replay/test_timing.py
python -B replay/timing.py
python -B replay/diagnose.py
```

These commands check the formula, order, log consistency and file fingerprints, then recompute the summary. They do not rerun the simulations. To measure again, supply an unused local output path.

```sh
python -B replay/timing.py --measure new-run.json
python -B replay/timing.py --check new-run.json
```

Add `--root DIR` to point to the trusted repository containing `model/` and `source/` when the timing script is located elsewhere. The local plan must remain beside the script. No network access or additional packages are needed. The benchmark starts child Python interpreters with `-B -S` and never passes a data-writing option to the model. The optional timing log contains no host names or file paths specific to a workstation.
