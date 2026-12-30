# What if one peak falls below baseline?

**Check signs at the level at which gain can vary.** In a constructed week-12 case, both groups have positive mean peaks and every eye has positive a and b magnitudes. If each group has one gain, the smallest adjusted difference in mean peak changes is +4.64 µV. If each mouse can have a separate gain, it is −0.13 µV. These are exact extrema rounded for presentation, conditional on the constructed measurements. They say nothing about whether a negative peak actually occurred in the original cohort.

## What a lab needs to retain

Take P = b−a, the signed voltage at the b peak relative to the pre-flash reference. Use the same recordings and weights in both waves. Keep the baseline and later group means of P, and for each group retain the later **mean negative part** N = weighted mean of max(−P,0). Include zeros and use the original weights. If gain varies by mouse, average both eyes **before** taking the negative part. If gain varies by eye, take the negative part for each eye first.

For gains in [1/G,G], no additive error in P and fixed observations, write X for the starting mean and F for the later measured mean in each group. The minimum corrected difference in changes (V minus R) with independent gains at the specified level is

```
F_V/G − X_V − G F_R + X_R − (G − 1/G) (N_R + N_V).
```

Positive V peaks minimize at inverse gain 1/G, negative V peaks at G. Reverse those choices in R. With **one gain per group**, N in each group is simply max(−F,0). For a **single common gain across both groups**, minimize the uncorrected final difference multiplied by 1/G or G, then subtract the initial difference. This example concerns the derived P endpoint alone. A [joint fit](../jointcheck/README.md) also requires the same gains to satisfy the wave constraints.

## An explicit check

Use [Shayan Figure 4B](https://doi.org/10.1016/j.exer.2026.111312) week-12 dark-adapted changes and the [two readings](../verify/README.md). Reuse the [independent Mdx2cv wild-type control panel](../scales/README.md) at +0.3 log cd·s/m² for hypothetical starting levels. Assign R ranks 1, 2, 3, 4, 12 and V ranks 5, 6, 7, 9, 11. Use each bilateral baseline mean as the start for both synthetic sides. Use G = 1.15. No cross-study identities are inferred. This is a post hoc counterexample selected to probe a mathematical assumption. These eyes were never measured as one longitudinal study.

| Chart choice | Largest SEM-cap discrepancy, px | Smallest a or b, µV | Lowest final mouse P, µV | Group gains, µV | Mouse gains, µV |
|---|---:|---:|---:|---:|---:|
| One set of coordinates within ±2 of both readings | 1.974 | 89.87 | −84.90 | +4.635 | −0.127 |
| First reading, ±4 | 2.974 | 90.03 | −82.73 | +2.224 | −2.416 |
| Second reading, ±4 | 3.003 | 89.71 | −83.45 | +2.710 | −1.970 |

The first row uses the same hypothetical coordinates for both digitizations. Move both a-axis ticks up two pixels. Choose the largest allowed a dot rows in R and the smallest in V within the two pixel boxes. Keep the b axis fixed. Move the average of both b readings uniformly within each series to reproduce the reported −94.1 and −22.3 µV means exactly. The two later checks move a ticks and dots by three pixels relative to a single reading. Dot pairings remain the same throughout.

The [replay](signed.py) checks every selected dot, axis, zero mark, printed b mean and SEM cap with five synthetic bilateral averages. It enumerates the four extreme assignments of group gains and all 1,024 extreme assignments of mouse gains, and verifies the formula with rational arithmetic. In the first row the R and V final group means are +189.73 and +299.83 µV. One R mouse mean is negative. The original chart does not supply wave linkage or the actual baseline. A reversal in this artificial example does not establish an actual reversal of the published b-wave effect.

Run `python -B -S signed.py` here, or pass `--root` with the project directory. Derived control summaries adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include control selection, synthetic pairing and comparison of gain assumptions.
