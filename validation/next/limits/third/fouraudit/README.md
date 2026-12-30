# What changes when the chart must agree with both readings?

At four pixels, **one transcription permits a fixed gain per mouse** in a constructed Mdx example. Requiring agreement with both transcriptions eliminates every Mdx group assignment under the limits below. They are two readings of the same [Shayan figure](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp). This extra condition tests sensitivity to chart interpretation. Neither result identifies the original eyes or validates a recording explanation.

## Reproduce the checks

Run from this folder in the full project, with Python 3.10 or newer. These scripts use the standard library and read the archived summaries. Each accepts `--root PATH` for a separate project copy.

```sh
python -B -S ../fourfit/check.py --json | python -B -S audit.py --exact
python -B -S ../fourfit/check.py --interior --json | python -B -S audit.py --exact
python -B -S ../fourfit/positive.py --json | python -B -S audit.py --positive
python -B -S both.py
python -B -S peak.py
```

## Check each constructed assignment

[audit.py](audit.py) takes 40 synthetic rows on standard input or a JSON path. It uses transcribed axis labels from Figure 4B, checks the archived b means against the four values in [Results P21](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) and applies the five-mouse convention in P18 and P41. R is Reg-2.3 and V is Vit D-15. Each animal retains its two slots and a single reciprocal gain h across weeks 8 and 12. Each visit uses all ten dots once per arm and wave. Both arms share the axis. For the five bilateral means, SEM² equals the sum of the ten squared pairwise differences divided by 100. The verifier checks both caps, both endpoint ticks and the transcribed zero, then recomputes the corrected changes exactly.

* [Holding published b means fixed](../fourfit/README.md) allows two negative week-8 peaks P = b − a. Both measured wave magnitudes remain positive.
* [Allowing rounding](../fourfit/Positive.md) permits positive P throughout. Week-8 b means are 0.0499999 µV from the printed values. The largest cap residual is 3.999952 pixels. The largest dot residual against the second reading is 5.99998 pixels.

Additional intermediate ticks are outside this test. The separate week-12 a tick estimates use the brightness deficit from white across image columns 192–197 in five-row windows centered at 1482, 1544 and 1606. The resulting weighted row centers are about 1482.348, 1544.392 and 1606.348. Subpixel differences describe a calculation on one raster.

## Require both transcriptions

[both.py](both.py) tests all 2,018,016 ordered pairs of disjoint groups of five among 16 Mdx controls at +0.3. Keep one h per mouse in [1/1.15, 1.15] and allow a net trough term of up to 20 µV per eye and date. Permit signed peaks and ±0.05 µV on each printed week-8 b mean. Apply the [two-visit inequality](../README.md) using the week-12 a and week-8 peak changes.

1. Use both sets of sorted dot intervals. Sorting preserves feasibility for equal-width overlapping intervals by exchanging out-of-order assignments. Orient each column in the direction that favors a fit. Keep the smaller upper endpoint for each dot and extend its box back eight pixels. This relaxation covers every simultaneous reading.
2. Enumerate all 945 bilateral pairings per column. Bound the oriented mean plus SEM by the outer cap allowance. For any centered vector z and N ≥ √(20 Σzᵢ²), Cauchy gives Σ(N + 5zᵢ)xᵢ ≤ 5N cap for the five oriented pair means xᵢ. [The code](both.py) subtracts nonnegative multiples of this inequality from the score, then maximizes each remaining term over its own box. Each rational upper bound stands alone. Incomplete optimization only weakens exclusion.
3. The residual is affine in each h. Check its two endpoints for each of the five animals in an arm. Enumerate disjoint arm assignments directly. Successive multipliers 1.45, 1.23 and 1.30 leave 279, 32 and zero. The smallest positive exclusion margin is about 0.000042 µV. This calculation is conditional on exact chart boxes.

## Allow separate eye gains

[peak.py](peak.py) checks a different question at week 8 with G = 1.10, either reading separately, and the [paired side differences](../differences.csv). It enumerates disjoint sets, assigns endpoint gains by sorting ten peaks per arm, and optimizes each centered b term individually. Half-difference rounding affects only pairs with unequal gains because the two errors cancel otherwise. Across 968 panel, reading and count combinations, the lower bound on V minus R in corrected P change is 12.63446 µV. An extra error on P at each visit must reach at least 3.15145 µV to erase it. The divisor is two plus the sum of the two mean reciprocal gains.

Control derivatives adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) through bilateral summaries, reassignment and bounds.

## Optional independent check of each reading

Run `python -B -S partition.py` here. [This check](partition.py) uses a separate subdivision of the gain ranges to verify the [narrow result](../Edge.md). The limits are G = 1.15 and a net shift up to 20 µV. Allow ±0.05 µV for each printed week-8 b mean.

| Reading and condition | After three successive multiplier tests | After checking the full gain box | After subdivision |
|---|---:|---:|---:|
| First, every mouse has nonnegative week-8 P | 2,129 → 1,047 → 468 | 11 | 1 |
| Second, either sign of P allowed | 428 → 115 → 17 | 10 | 0 |

The first three tests use 1.45, 1.23 and 1.30 with the rational chart bounds above. Intermediate counts depend on the order and choice of bounds. For each surviving group assignment, take all 1,024 endpoints of the ten reciprocal gain intervals. Each gives lower bounds on two residuals, the week-12 a contrast after allowing the full shift and the reversed week-8 peak contrast. When measured P is nonnegative, raising a reciprocal gain in R or lowering one in V can only reduce that peak residual. The resulting lower bounds also apply to the original gains.

Within a box the two residuals for fixed data are affine in the gains. If some nonnegative multiplier makes the first bound plus that multiple of the second strictly positive at every corner, the whole box is excluded. The script checks the intersection of the allowed multiplier intervals. For a closer test, split each V interval one quarter of the way from its lower to its upper endpoint. Check all 32 resulting boxes separately, each with 1,024 corners.

Only R ranks 1, 5, 6, 14, 15 and V ranks 7, 9, 10, 11, 12 remain for the first reading. The [positive example](../fourfit/Positive.md) demonstrates feasibility. This identifies a hypothetical grouping under the assumptions. It supplies no eye identities. Repeating subdivision on the R intervals for this last group assignment excludes it if either the printed tolerance falls to ±0.049 µV or the net shift limit falls to 19.995 µV, with the other limit unchanged.
