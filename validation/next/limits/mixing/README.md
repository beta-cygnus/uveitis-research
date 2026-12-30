# When does averaging change the answer?

**Keep the individual ERGs.** In the brighter control scenarios the [one-gain-per-group calculation](../Population.md) rules out a joint explanation at a 20 µV net trough allowance. The conclusion changes when recording gains can differ between animals. In one [exact construction](../mixedwitness/README.md), even holding each mouse's gain fixed at both follow-ups works at G = 1.15 with shifts of 16.31 and 18.59 µV. Those are hypothetical values that reproduce the group means. They do not reconstruct individual Shayan dots, estimate the chance of a recording error or establish its cause.

How much of the original exclusion survives? At G = 1.15, even a much more flexible fit in this stress test still needs **over 7.65 µV** somewhere across the two dates. This lower bound applies only if no group has final signal-share distance above 0.181, every final peak is nonnegative, and the brighter control assignments are used as hypothetical starts. A lab with actual profiles can test its own assumptions directly.

[Plan](../MixingPlan.md) · [Independent control measurements](../distances/README.md) · [Proof for unknown profiles](../mixingproof/README.md) · [Numerical certificates](support.csv) · [Constructive examples](../mixedwitness/README.md) · [Additional chart constraints](../mixedwitness/Dots.md)

## What the control eyes tell us

Let a be the depth of the a-wave trough and b the amplitude from there to the b-wave peak. The signed peak relative to the pre-flash reference is P = b − a. Suppose each final a and P is nonnegative and both group means are positive. Let α and π be the normalized shares of each group's final a and P supplied by each eye, using the original weights. Their total variation D = ½ Σ |αᵢ − πᵢ| quantifies how differently the two signals weight the eyes. If every eye has the same a-to-P ratio then D = 0. This is not a gain estimate.

The maxima over 13,896 overlapping five-mouse subsets were 0.180532 at +0.3 log cd·s/m² and 0.241677 at −0.7. The original recordings are single-session [Liber et al. controls](https://doi.org/10.12751/g-node.91g71z). We use 0.181 and 0.242 as hypothetical **final** distance caps, rounded upward separately. This reuses the same eyes to set scales and form initial groups. It does not imply that disease, stimulus or follow-up profiles preserve those caps.

The [first group example](../Use.md) at week 12 and G = 1.15 requires at least 0.46542 for a pure-gain fit, with a zero peak at the theoretical boundary. No control subset at either level reached that distance. At week 8 even unlimited D cannot fix the nominal peak difference at this split and gain range. Other assignments need separate checks.

## Bounds across all disjoint groups

These are conservative **lower bounds** on U in µV, rounded down. Each cell covers all 6,070,680 assignments at that level and both readings. It allows free gain changes across dates and across eyes within each group. For the stressed result, dots and shared axis positions can move by ±4 pixels and printed b means retain their rounding allowance. The initial amplitudes are fixed within a comparison. We allow either date to choose any assignment to get a safe lower bound. A positive lower bound at one date also holds for a fit to both dates with one assignment.

| Level | G | Maximum D | Week 8 nominal | Week 12 nominal | Week 8 stressed | Week 12 stressed |
|---|---:|---:|---:|---:|---:|---:|
| +0.3 | 1.15 | 0.181 | 12.033 | 12.984 | 5.662 | 7.657 |
| +0.3 | 1.20 | 0.181 | 4.445 | 5.725 | 0 | 0.807 |
| −0.7 | 1.15 | 0.242 | 0 | 3.098 | 0 | 0 |
| −0.7 | 1.20 | 0.242 | 0 | 0 | 0 | 0 |

Zero means this inequality is inconclusive. It does not show a fit. The lower-level analysis is a post hoc sensitivity check. The +0.3 Mdx example at G = 1.15 uses the pooled distance cap across panels. A [separate construction](../mixedwitness/README.md) permits 3.8 pixels and uses D = 0.126, below the Mdx-specific maximum, with a largest shift of 17.286 µV. All conclusions concern observable group means conditional on matching wave definitions and weights.

## Certificate

Write x,y for the mean reciprocal gains weighted by P in R,V, and s,t for the corresponding values weighted by a. These are all in [1/G,G]. The share restriction gives |s−x| and |t−y| ≤ (G−1/G)D. For each group these two reciprocal averages therefore lie in a square with two corners cut off.

For wave W define `F(W,i,j) = j W_V1 − i W_R1 − (W_V0 − W_R0)`. A feasible fit has F(P,x,y) = 0 because subtracting the two amplitudes removes any shared trough. Each eye's absolute net shift on the later scale is at most U. Its correction is multiplied by at most G. Each group is normalized, so |F(a,s,t)| ≤ 2 G U. It follows for **any** slope λ that

```
−2 G U ≤ F(a,s,t) − λ F(P,x,y).
```

An upper bound B for the right side gives U ≥ max(0,−B/(2G)). To compute B, check all pairs of group vertices. With the gains fixed, each control mouse has one R score and one V score. Sort the mice by decreasing R score minus V score. A pair out of this order could be swapped without lowering the sum. Try every dividing point and select the best five on each side independently. This covers every disjoint split, including unused mice and ties. The remaining chart term uses the shared tick extrema from the [original proof](../popreview/README.md). For fixed chart and assignment the expression is affine in the gain averages, so the vertex check suffices.

Run `python -B -S support.py`. The [checker](support.py) uses rational arithmetic with fixed post hoc slopes and verifies the split algorithm against brute force on small panels. Optimal slopes are unnecessary for validity. The relaxation ignores some constraints, including the individual dot positions and nonnegative corrected amplitudes. That only weakens the exclusion. All reported thresholds are scenario bounds. The derived control summaries in [support.csv](support.csv) retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and the [underlying credits](../scales/README.md).
