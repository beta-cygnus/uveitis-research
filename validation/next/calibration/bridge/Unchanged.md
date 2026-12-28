# Do the recordings require a change in effective input?

**One eye illustrates the risk of using gain alone.** With a 10% allowance per magnitude and a gain between 1/1.10 and 1.10, the [zero-offset analysis](../../pig/smooth/Exact.md) excluded unchanged input for B416 OD. A shared trough shift bounded by 10 µV at each strength admits unchanged input. No effective input, gain or shift was independently measured here.

At the last step the earlier b magnitude is 153.29 µV and the later one 215.44 µV. Even with the highest allowed gain the later shift must reach at least

`215.44/1.10 − 1.10 × 153.29/0.90 = 84151/9900 µV ≈ 8.5001 µV`.

The exact bound suffices across **all four** steps and both waves. Thus even 8.5 µV falls just short using the printed numbers. This precision documents arithmetic only. See [the gain boundary](NoShift.md).

The [continuous input calculation](Inputs.md) asks how far a change in either direction can go at this boundary.

## How often does the decision change?

This post hoc check uses the same [eleven right eyes](../../pig/Source.md) and [sign and timing screen](../../pig/audit/README.md) at dark-adapted steps 3–6. Each entry counts compatible eyes out of 11 at a 10% allowance per value. Columns give the maximum absolute shift U in µV.

| Permitted gain | 0 | 5 | 10 | 20 | 50 | 100 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 2 | 2 | 3 | 3 | 3 |
| 1/1.10 to 1.10 | 2 | 3 | 5 | 6 | 6 | 7 |
| 1/1.15 to 1.15 | 5 | 5 | 7 | 7 | 8 | 9 |
| Any positive | 6 | 7 | 9 | 9 | 9 | 10 |

At the 1.10 limit, increasing U from zero to 10 adds B416, B434 and B438. Removing the curve restrictions did **not** change any yes/no result across the [1,056 settings](unchanged.csv), including 0%, 5%, 10% and 20% allowances. An [independent calculation](Optional.md) also found agreement for all 176 minimum-offset tests, including infeasibility. For these eyes at fixed input, the tested gain and error limits suffice to reproduce those decisions. This does not establish agreement for other gain limits, other errors or other input ratios.

## Exact test

At q = 1 the four nominal inputs are shared across visits in the ratio 10:30:100:300. The underlying positive a magnitudes are nondecreasing. The b magnitudes may rise then fall. For each adjacent pair, larger/smaller cannot exceed the input ratio ([log-slope limit K = 1](../../pig/smooth/PLAN.md)). Enumerate all four possible b peaks, allowing ties and endpoint peaks. Shape applies before later shifts. With baseline knots A and B, later fitted values are gA + u and gB + u. Each eye has one gain across steps and a separate signed u per step.

For relative allowance e, each observed m bounds its fitted value by m/(1+e) and m/(1−e). Given later boxes [a,b] and [c,d], the existence of a common offset requires and suffices for

```text
r(a−U) ≤ A   ≤ r(b+U)
r(c−U) ≤ B   ≤ r(d+U)
r(a−d) ≤ A−B ≤ r(b−c)
```

Here r = 1/g. Include baseline boxes, reciprocal gain bounds and adjacent knot inequalities. Positive baseline lower bounds exclude r = 0. The [exact solver](../records/joint.py) checks nine variables. Every success is reconstructed in the original equations. Every rejected peak gives a checked linear contradiction.

Run `python -B -S unchanged.py` here. Only `--write` regenerates the CSV. Gain codes fixed, ten, fifteen and free follow the table order. Replay compares all 132 overlapping zero-offset decisions against the [earlier ranges](../../pig/smooth/ranges.csv) and separately clips the [unrestricted-shape gain intervals](../observed/README.md) at every U and gain limit.

Derived calculations from [Czech Academy of Sciences, Institute of Animal Physiology and Genetics, 2025](https://doi.org/10.5281/zenodo.15130305), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [associated article](https://doi.org/10.1167/iovs.66.1.48). This is a measurement example outside uveitis. A failed model cannot establish optical change, tissue damage or a threshold for another study.
