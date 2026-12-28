# How far would effective light have to shift?

This version sets the shared trough offset to zero. The [later recording analysis](../../calibration/bridge/Inputs.md) shows why the direction of change depends on that choice.

**The apparent need for less light can disappear when the gain assumption changes.** In B416 OD, the eye with terminal atrophy and inflammatory cells, a 10% tolerance and a log-slope limit of 1 allow a later effective input between about 46% and 96% of the first session's input if gain is constrained to 1/1.10–1.10. At a gain of 1.15, **unchanged input also fits**. The difference comes from the imposed gain limit. Neither input nor gain was measured.

[Question and assumptions](PLAN.md) · [Observed changes](../README.md) · [Independent exact proof](Exact.md) · [All intervals](ranges.csv) · [Runtime](../../parallel/README.md)

## Sensitivity to the shape and scale

Both waves use the same positive input ratio q within [1/3, 3] and the same gain g. We allow 10% error on each amplitude relative to its fitted value. All rows refer to the same eleven right eyes and four stronger steps. A log-slope cap K means that changing the input by a factor h ≥ 1 can change the magnitude by at most a factor h to the power K. The shape can have flat portions.

| Maximum absolute log slope K | Fit with g=1 | Fit with 1/1.10 ≤ g ≤ 1.10 | Fit with g free | B416 input interval under the middle gain restriction |
|---:|---:|---:|---:|---:|
| 0.5 | 4 | 5 | 8 | 0.633–0.915 |
| 1 | 5 | 6 | 9 | 0.459–0.957 |
| 2 | 5 | 6 | 9 | 0.391–0.978 |
| 4 | 5 | 6 | 9 | 0.361–0.989 |
| 8 | 5 | 6 | 9 | 0.347–0.994 |

For K = 1 and the middle gain restriction, three eyes require lower effective input, one requires higher input and two admit unchanged input. The five remaining eyes have no solution within these assumptions. Requiring the same direction for the entire cohort would lose this distinction. The [B416 proof](Exact.md) isolates two constraints using printed amplitudes. At 10% and K = 0.5, the minimum gain permitting q = 1 for B416 is about 1.149906. The [recorded reference](../reference/README.md) is another source of uncertainty.

No model fit or failure tells us whether corneal haze, pupil area, calibration, acquisition or a change in retinal function produced the data. This surgical measurement example is separate from the [mouse inflammation counts](../../eyes/Detection.md). The latter concern the detection of visible cells in selected sections. There is no conversion from that detection fraction to ERG light delivery here.

## How the continuous calculation works

Use log input, log amplitude and the nominal step order from the [profile analysis](../Method.md). Denote log q by h and log g by z. The four inputs at each session have just two possible interleavings, on either side of q = 1. At q equal to 1/3, 1 or 3 any coincident points have zero separation and must have identical underlying response.

For a given branch, wave and candidate peak, each log amplitude occupies an interval from log(y) − v z − log(1+e) to log(y) − v z − log(1−e). Here v is zero early and one later. For any two knots i and j, sum the largest allowable rise along the path from j to i to get D(i,j). A segment contributes K times the distance when the direction permits a rise, and zero otherwise. This sum is linear in h. Each lower bound at i must be at most the upper bound at j plus D(i,j).

These inequalities suffice. At j assign the largest lower bound at i minus D(i,j) over all i. This choice meets every interval and every adjacent difference bound by the path inequalities. Linear interpolation between knots gives the desired shape. For a, require a nondecreasing curve. For b, enumerate each possible peak position. An unobserved interior peak can be replaced by the higher adjacent sampled value while preserving the absolute slope bound.

Combining both waves gives linear constraints on h and z. Eliminate z by requiring each lower limit to be at most each upper one. Clip h for every resulting inequality. Union the resulting intervals over peaks and branches and convert back to q. The algorithm retains gaps. Across 660 scenarios, 366 have no feasible q, 282 have one interval and 12 have two. Scenarios reuse the same observations and are not independent experiments.

Run `python -B -S projection.py` and `python -B -S exact.py` here. The first uses log coordinates and a numerical tolerance of 10⁻¹¹. The second instead propagates adjacent interval bounds using rational powers and confirms every feasible endpoint including singletons within the last displayed decimal. In [ranges.csv](ranges.csv), part 0 represents an empty set, while 1 and 2 index the separate closed intervals. Extra digits support calculation, without implying measurement accuracy.
