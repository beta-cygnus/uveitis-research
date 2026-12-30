# Does a disputed rat code change the result?

**The conclusion depends more on roster coverage than on that pairing.** Eight of ten first reports place the right-eye b mark at or after 50 ms. Nine of ten later reports put it at or before 48 ms. If the same ten eyes were represented on both dates, **at least seven** must have an earlier mark in every possible assignment. Even allowing half a millisecond of rounding at both readings preserves these seven directions. A vertical scale factor by itself cannot move a fixed peak time.

We independently reread all 20 scotopic 3.0 report tables in the [public rat supplement](https://doi.org/10.3389/fmed.2025.1502787). The report suffix, test day, 80 times and 80 a and b amplitudes agreed with [the transcription](dark.csv). The prefix differs between pages 31 and 34. This calculation leaves their identity unresolved. The [record checks](Methods.md) describe additional dates, labels and agreement limits.

## Remove the uncertain matches

At each date set P = B − A, with both positive magnitudes sharing the same trough. Count ratios outside the inclusive interval [1/1.10, 1.10]. The comparison is illustrative. A ratio can change through physiology, reference, response timing, peak selection or signal quality. It is not an instrument calibration.

| Complete roster assumed | Links held fixed | Assignments | Minimum outside | Minimum mean absolute ΔP, µV | Minimum after rounding, µV | Minimum earlier b marks |
|---|---|---:|---:|---:|---:|---:|
| Seven full headers | All seven | 1 | 7 | 21.320 | 21.1457 | 6 |
| Nine matching codes | All nine | 1 | 9 | 22.327 | 22.1517 | 8 |
| Nine matching codes | Seven full headers | 2 | 9 | 20.260 | 20.0850 | 8 |
| Ten printed records | Seven full headers | 6 | 10 | 19.834 | 19.6565 | 8 |
| Ten printed records | None | 3,628,800 | 5 | 6.518 | 6.3405 | 7 |

Each minimum is separate. The counts stay the same with the stated rounding. Without verified overlap, retain the date-specific counts and withhold the individual-change conclusions. The seven complete headers give the most conservative directly linked example. No assignment can establish that a missing eye or changed animal is the same individual.

## What if only some eyes repeat?

If **m** distinct eyes are known to repeat among the ten records at each date but all keys are hidden, at least max(0, m − 5) ratios fall outside and at least max(0, m − 3) b marks come earlier. For example, if seven eyes repeat, at least two ratios are outside and at least four b marks come earlier. Any partial assignment extends to a complete one by filling the missing slots. Conversely, dropping adverse pairs from a complete minimizing assignment attains each bound separately. This calculation does not establish the overlap itself.

## Why the lower bounds hold

* All seven fixed pairs lie outside. Among the other three records on each date, **none of the nine possible pairings** puts the ratio inside.
* With every identity hidden, six first records together have only one possible later partner inside the interval. At least five of those six must fall outside. A complete assignment reaches this lower bound.
* Allow each printed A and B to vary independently by half the last place at three significant figures, including omitted trailing zeros. Subtract their intervals to bound P. All remain positive. Compare interval endpoints for the ratio and use the distance between intervals for the smallest absolute change. This models printing precision only.

Run `python -B -S matching.py` in this folder. The [script](matching.py) uses exact fractions. It tries each remaining partner for the next free record, saves results for repeated subsets, and checks the counting arguments separately. All rows reuse one archive. They provide no additional biological replication.

Source data from Hong Chen and colleagues, [Frontiers in Medicine](https://doi.org/10.3389/fmed.2025.1502787), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include reading printed tables, taking signed differences, masking links and computing assignment bounds.
