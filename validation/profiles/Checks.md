# Independent check on ordered response profiles

**The strength grid hides the size of the horizontal shift.** On both [rabbit grids](../../repeat/Audit.md), adjacent inputs increase by at least a factor of three. Within the range 0.5–2 the only crossing between earlier and later inputs is at q = 1. With a free nondecreasing response, any q strictly between 1 and 3 gives the same ordering. The same is true strictly between 1/3 and 1.

Consequently [0.999, 1.001] and [0.5, 2] give identical feasibility. Also [1, 2] and q fixed at 2 give identical feasibility. Allowing equality at 1 adds no solution since a tie imposes both order constraints. This explains why a mathematical witness cannot estimate how much the delivered light changed. Smoothness alone without a slope bound would still allow an arbitrarily steep transition between observed inputs.

## Construction

Use the same strictly increasing positive strength list s at both visits. The observed peaks x and y are positive. The model uses one nondecreasing function F of effective input, plus one positive gain g and input factor q for the later visit. Error e in [0,1) bounds the magnitude of each relative deviation from the true peak. For an observed peak z the corresponding true-peak range is [z/(1+e), z/(1−e)]. For the second visit divide that interval by g to put it on the scale of F.

[The independent implementation](independent.py) sorts the pooled inputs s and q·s. It visits each ratio of earlier to later strength within the allowed q range, both range ends, and one midpoint per open gap. No ordering can change inside a gap. For each order it keeps the largest true-peak lower limits A and B encountered in visits one and two, respectively, before dividing B by g. Include **all** observations at a tied input before testing any upper limit there.

* For an earlier upper limit U require A ≤ U and g ≥ B/U.
* For a later upper limit V require B ≤ V and, if A > 0, g ≤ V/A.

These conditions suffice. Assign F the value max(A, B/g) at each input. These values never decrease, lie inside every applicable interval and can be interpolated. Merge overlapping or touching intervals across orders. The function `accepted(strengths, x, y, qmin, qmax, e)` returns exact rational endpoint pairs. A lower limit of zero excludes zero, and `None` as upper limit denotes no finite cap.

A union can have gaps. With s = (1,3), x = (1,4), y = (2,6), q between 0.5 and 2 and zero error, the exact result is [1/2,3/2] ∪ [2,6]. A report of the outer endpoints alone would admit impossible gains.

For fixed gain, `optical_error` first divides the later observations by g. Within each ordering a larger value a preceding a smaller b, including ties in input, requires error at least (a−b)/(a+b). Take the largest such requirement or zero, then the minimum over orders. A contradiction within one visit already rules out every combination of q and g at that error.

## Replay and limits

Run `python -B -S validation/profiles/independent.py` from the repository root. Use `--root PATH` to select a repository copy. Python 3.10+ and the standard library suffice. Exact fractions or decimal strings are preferable to computed floats.

The ten tests include known recoveries, invalid records, ties, reciprocal transformations and a comparison to [the main implementation](profile_bounds.py). The comparison covers 56 synthetic cases and 240 rabbit cases, each at four errors (0%, 5%, 10%, 20%). It checks 1,184 gain sets, 296 within-visit order limits and 308 fixed-gain minima including g = 1 in every case. It verifies the returned q and response knots directly against every observation and tests rejection just below each positive minimum.

The 240 cases reuse five animals. They combine two sides, two adjacent pairs of blocks, two link rules, two strength grids and three allowed input ranges. These are software checks, with no increase in independent sample size. The [source audit](../../repeat/Audit.md) documents date, identifier and recording-quality limitations. A failure can come from peak selection, a nonmonotone region, or a change outside this model. A passing profile cannot distinguish optical, technical and physiological explanations.
