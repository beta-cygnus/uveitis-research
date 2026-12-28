# Optional check of the shared-baseline solvers

**All 834 test decisions agreed.** The independent calculation recovered 510 feasible profiles and 312 outright contradictions. Another 12 cases would pass a relaxed linear test that allows a zero inverse gain. Both [bounded](Joint.md) and [unrestricted](Free.md) implementations handled their respective tests correctly. These are repeated software checks, not 834 independent observations.

Run from this folder with Python and the optional packages installed. Tested with Python 3.12.14, highspy 1.12.0 and NumPy 2.3.5. The standard checks need neither package. This script uses the included data only and writes no results.

```text
python -B lp_audit.py
```

## What is checked

* 600 decisions use 300 seeded fractional profiles, 100 each with one, two and three follow-ups. Each runs with a finite offset bound and again without one.
* 152 use the [11 printed right-eye comparisons](../observed/README.md) with one follow-up each. Four reading allowances and three offset settings give 132 decisions. For all ten strictly positive minimum offsets in the single-visit results, the exact limit worked and lowering it by 0.001 µV failed. This checks those two values without claiming an independent solution of the continuous minimization problem.
* 48 use three fictional eyes from [the local example](fictional.csv) and [the joint example](fictional_joint.csv) at four allowances and four offset settings. Another 34 test cycles, sign reversals, equal magnitudes and exact boundaries.

| Allowance | Compatible at 0 µV | At 20 µV | Unrestricted |
|---|---:|---:|---:|
| 0% | 0 | 0 | 0 |
| 5% | 0 | 3 | 5 |
| 10% | 6 | 9 | 10 |
| 20% | 9 | 9 | 10 |

Each entry counts the same 11 right eyes in a non-uveitis archive. These hypothetical settings test arithmetic under an assumed common effective input. They cannot establish recording quality, explain a change or validate several follow-ups empirically.

## Why strict positivity matters

For a reported magnitude `y` let `[L,H] = [y/(1+e), y/(1−e)]`. Keep a single fitted baseline `X` in its interval per wave and step across all visits. At each later visit introduce an inverse gain `q = 1/g` shared across strengths and a scaled offset `h = q u` at each step shared by both waves. Require

```text
q L ≤ X + h ≤ q H
−q U ≤ h ≤ q U      for a finite offset bound U only
0 ≤ z ≤ 1, z ≤ q    for every later visit
```

Maximize `z`. Any finite positive gains allow a positive minimum inverse gain capped at one. Conversely, if `z > 0`, recover `g = 1/q` and `u = h/q`. Simply allowing `q = 0` can turn two distinct later magnitudes into the same zero after multiplication. For example, with zero allowance a baseline (5,5) can never become (5,6) under one gain and a shared shift. Yet `q = 0, h = −5` satisfies both relaxed inequalities with unrestricted shifts.

All 12 zero-only cases used unrestricted shifts. Seven were generated profiles, three were sign or equality tests and two were the fictional reversal at 5% and 10%. None were printed eye comparisons.

HiGHS proposes an active basis or dual support for the full linear program. The checker solves those equations again with exact fractions. Positive cases must pass the original unscaled amplitude and shift bounds. For outright contradictions a nonnegative combination of inequalities must give `0 ≤ −1`. For zero-only cases the checker requires a feasible relaxed point and a nonnegative combination giving `z ≤ 0`. If no exact certificate can be recovered the check stops. A numerical solver verdict alone cannot produce a pass.
