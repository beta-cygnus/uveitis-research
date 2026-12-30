# How narrow is the four-pixel result?

**One hypothetical Mdx split can keep all peaks nonnegative under the first reading. None can under the second.** The [positive construction](../third/fourfit/Positive.md) shows existence for R ranks 1, 5, 6, 14, 15 and V ranks 7, 9, 10, 11, 12. The argument below excludes every other split under those assumptions. Neither the markers nor the ranks identify study animals.

Even that possibility disappears under either of two separate changes.

* Reduce the tolerance on both printed week-8 b means from ±0.050 to ±0.049 µV.
* Reduce the maximum absolute trough shift from 20 to 19.995 µV.

These are post hoc sensitivity checks. They show how close the example lies to the imposed limits. They do not justify either precision assumption. The [signed construction](../third/fourfit/README.md) uses different ranks and permits negative peaks. Requiring **one chart that fits both dot readings** excludes every Mdx split even with signed peaks. The readings come from one image and supply no independent validation.

## What is covered

Use the [Shayan chart](../../shayan/Methods.md) at weeks 8 and 12 with the five bilateral means convention. Use the 16 unrelated Mdx control rows at +0.3 log cd·s/m² from the [scale exercise](../scales/README.md) as hypothetical baselines. Stimuli and recording systems differ. The [earlier bound](../third/README.md) handles the other three panels at G ≤ 1.15. Here each mouse has one reciprocal gain h between L = 1/1.15 and H = 1.15 across both eyes, waves and dates. Each eye and date can have its own shift u with |u| ≤ U, common to both waves. The adjustment is h(w−u) on each measured magnitude w. There is no limit on signal-share variation here.

Run `python -B -S proof.py` here or pass `--root PATH` for the repository root. The scripts use standard Python, exact integer or rational arithmetic and outward bounds. The starting count is 2,018,016 disjoint ordered choices of five controls for R and five for V.

| Reading and week-8 peak condition | After slope tests | After gain ordering | After subdivision |
|---|---:|---:|---:|
| 1, signed | 315 | 282 | 95 |
| 1, nonnegative | 111 | 11 | 1 |
| 2, signed | 14 | 10 | 0 |
| 2, nonnegative | 0 | 0 | 0 |

[Signed-peak bounds](Signed.md) also test whether a small gain change can restore agreement. Surviving counts are upper bounds until a separate construction passes. The signs apply to the measured week-8 peak averaged within each mouse. Nonnegative peaks in every eye imply this condition. The proof does not cover separate gains per eye, a switch of controls or gain changes across dates.

## Why the exclusions hold

Let A be measured a magnitude and P = b−A. Each value is averaged across a mouse's two eyes. Write s = +1 for R and −1 for V, and Σ for the sum of the two within-group averages. Equal corrected group changes in both waves at both visits require

```
X = Σ [s(h A₁₂ − A₀) − U h] ≤ 0
Y = −Σ s(h P₈ − P₀) = 0.
```

It suffices to separate the possible lower bounds on (X,Y) from the closed negative quadrant. The proof relaxes the second equality to Y ≤ 0 and drops the week-12 b values, the zero tick and several other checks. With nonnegative P₈, raising any R gain or lowering any V gain in Y alone gives another valid lower bound.

### Chart bounds

Each dot and each shared endpoint tick can move by four pixels. Let z = s y for a and z = −s y for b, where y is the pixel row. [cap.py](cap.py) enumerates the 945 pairings of ten markers separately for each arm and wave. Each of the five pair means can move by four pixels. Sorting preserves these intervals, and matching sorted weights to sorted means maximizes a weighted sum. Dropping the ordering inside each box only enlarges the set.

Keep one necessary [cap constraint](../../../../errors/centres.csv) per set, mean(z) + SEM(z) ≤ C, where C is the upper oriented cap plus four pixels. SEM is the Euclidean norm of the centered five-vector divided by √20. For any zero-sum d, the vector q = d / (1 + floor(√(20 d·d))) satisfies q·z ≤ SEM(z). Each trial direction thus gives a linear inequality on the box. Starting at the best box corner, reduce the overage at least objective loss per unit reduction first. This gives the one-inequality maximum, rounded upward to 0.00001 pixel. An infeasible inequality rejects the box. Adaptive directions affect tightness only.

[edge.py](edge.py) and [curve.py](curve.py) use these upper bounds to minimize the signed weighted a change. For a b change, write d = H−L, w = (h−L)/d and β = 500/(bottom−top) in µV per pixel. For each group and multiplier γ obtain an upper bound K on mean((w−mean(w)+γ)z). Since a b change equals 200 + β(top−y), the signed weighted b change in one group is bounded above by

```
s (mean(h) − dγ) mean(b change) + d β K + s d γ (200 + β top).
```

Use the favorable ends of the [printed](../../../../mouse/means.csv) intervals around −101.3 and +6.7 µV. Sum the groups with common ticks. A linear fractional function with positive denominator attains its extremes at tick corners. Each multiplier choice gives a valid bound, so retain the tightest. The baseline terms left in X and Y are Σs(h−1)A₀ and −Σs(h−1)P₀.

### Gain bounds

1. At fixed unknown chart coordinates and assignments the residuals are affine in h. For each positive λ, a fit requires an endpoint vector with X + λY ≤ 0. For fixed counts of high gains, oppositely sorting baseline scores A₀−λP₀ and coefficients s(h−1) minimizes their sum. [edge.py](edge.py) uses integer masks to retain all eligible splits. The nonnegative check additionally raises all R gains in Y as a second bound for each R assignment.
2. A fixed ordering of the five gains expresses them as a mixture of nested high-gain sets. Mix the two arms by product weights. At least one contributing endpoint, called the anchor, must pass λ = 1.45. [nested.py](nested.py) tests all 32 × 32 possible high sets, keeping every set comparable by inclusion to the anchor in each arm. If any λ ≥ 0 makes X + λY strictly positive for all their lower points, this enlarged hull cannot fit. Equality is retained.
3. [refine.py](refine.py) recomputes bounds one quarter of the way from the anchor to selected endpoints whose segments meet the quadrant. These new points cover two smaller hulls. For anchor weight α and total selected weight m, if α ≥ 3m, replace all selected mass and 3m of anchor mass with new points. Otherwise use enough selected mass to absorb the entire anchor. One hull therefore omits the selected endpoints and the other omits the anchor. Separate each independently. Only the last surviving split and anchor need retesting at the tighter settings.
4. For [both readings](proof.py) the sorted latent dots must lie in the intersection of their two rankwise intervals. Use a covering four-pixel box centered at the smaller a coordinate in R and the larger in V. The week-8 b coordinates already agree. Signed survivors after slopes 1.45, 1.23 and 1.30 number 279, 32 and zero.

This is a sensitivity analysis of anonymous chart summaries. The control means adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) through averaging and hypothetical reassignment.
