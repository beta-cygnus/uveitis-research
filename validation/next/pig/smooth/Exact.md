# An exact check of the continuous shift ranges

**The assumed gain limit can decide whether an input shift is required.** For the [published B416 right-eye observations](../printed.csv), consider the four retained DA steps, a 10% tolerance per magnitude, and the [two-wave model](PLAN.md). At log-slope limit K = 1, restricting the shared gain g to [1/1.10, 1.10] requires a later effective input ratio q between 0.459274 and 0.956600, rounded. **Unchanged input is feasible at g = 1.15**, even for the stricter K = 0.5. Neither gain is measured. These are conditional fits to printed marker distances, with no inference about an actual optical change or the condition of the retina.

This calculation sets shared trough movement to **zero**. A [later analysis](../../calibration/bridge/Inputs.md) allows a strength-specific offset of up to 84151/9900 µV. At the same gain cap 1.10, slope limit 1 and allowance of 10%, dimmer, unchanged and brighter input all fit under that extension.

## Three inequalities for B416

Let c = 1.10/0.90 = 11/9. The earlier recording uses the nominal strengths x. The later response is g times the same curve at qx. A ratio of printed magnitudes can exceed the ratio of fitted magnitudes by at most c. Assume 1/3 ≤ q ≤ 3.

1. **Unit gain cannot work.** The earlier b magnitudes satisfy 221.87/170.31 > c at strengths 0.3 versus 1. A single-peaked curve must already be descending or flat at 1 and beyond. Because 3q ≥ 1, the later 215.44 at the highest strength needs g ≥ 215.44/(c × 170.31), about 1.035.
2. **Upper endpoint.** If g ≤ 1.10, the same 215.44 compared with the earlier 153.29 at strength 3 requires a higher curve value at 3q than at 3. Hence q < 1. The slope bound gives q ≤ (1.10 × c × 153.29 / 215.44)^(1/K).
3. **Lower endpoint.** Later a at nominal strength 0.3 is 45.81. Earlier a at 0.1 is 24.73. Monotonicity and the slope limit imply q ≥ (45.81 / (1.10 × c × 24.73))^(1/K) / 3.

Both endpoint bounds are attained for every tested K. At q = 1 the upper-endpoint comparison instead gives g ≥ 215.44/(c × 153.29) = 193896/168619. This is approximately 1.149906 and is itself feasible at K = 0.5. The distinction between 1.10 and 1.15 is a sensitivity to an assumption. Preserve the reference and gain information if available. See the [separate reference sensitivity](../reference/README.md).

## Independent replay

Run `python -B -S exact.py` here. It recomputes the [ranges](ranges.csv) directly from the [marker table](../audit/markers.csv) and [printed values](../printed.csv). Of 660 settings, 366 have no feasible q, 282 have one interval and 12 have two. For example, at K = 1, reciprocal-10% gain limits and 5% tolerance, B450 admits q from about 0.582 to 0.918 **or** 1.090 to 2.224. Filling the gap would incorrectly admit q = 1.

The checker propagates possible squared responses through adjacent knots. Write Q = q^(2K) and G = g². For neighboring nominal strengths x and y with visit indicators t and u (0 earlier, 1 later), the maximum upward squared-response ratio is (y/x)^(2K) × Q^(u−t). On an ascending segment multiply the prior upper endpoint by this factor, keeping the lower endpoint. On a descending segment divide the lower endpoint by it, keeping the upper. Intersect each result with the next observed interval, dividing later squared amplitudes by G. This propagation is exact because every intermediate ratio is allowed. Coincident inputs enforce equality.

All 2K here are integers. Every endpoint is a maximum or minimum of rational multiples of powers of Q and G. Comparing lower and upper terms leaves inequalities of the form Q^i G^j ≤ r with j equal to −1, 0 or 1. Every gain lower bound must meet every gain upper bound. Pairing these gives exact q bounds as positive roots of rationals. The checker considers both input orders and every b peak, merges touching intervals by exact powers, checks nesting, and verifies each nine-decimal endpoint within half a unit in its final place. No floating-point decision or external solver is required.

Measurements from Czech Academy of Sciences, Institute of Animal Physiology and Genetics, [Full-field electroretinography data](https://doi.org/10.5281/zenodo.15130305), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The inequalities and range checks are new calculations.
