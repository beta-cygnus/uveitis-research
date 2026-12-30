# Can one gain per mouse survive the plotted dots?

**Only a very narrow case survives when every peak is nonnegative.** At G = 1.15 and a 20 µV net shift allowance, a first reading of the four-pixel boxes permits exactly one allocation of starting mice to the two groups. A second reading permits none. This is a result about hypothetical baselines and anonymous dots. Neither reading establishes the identities, measurement precision or gain history of any of the original animals.

[How the two readings were made](../../shayan/Methods.md) · [Full exclusion argument](../fouredge/README.md) · [Constructed example](fourfit/Positive.md) · [Independent replay](fouraudit/README.md) · [Control sides](Paired.md)

## What changed the result?

Use all four +0.3 control panels. Assign five different mice to each group and allow each mouse its own gain, fixed across both eyes, waves and follow-ups. Use weeks 8 and 12. Compare the same group changes for both a and b. Allow the plotted axis endpoints, the recorded zero, dots and both caps of the standard error of the mean to move within their stated boxes. Use the same calibration for both groups in a panel and compute the caps on five bilateral means. Retain the reported b means within ±0.05 µV unless indicated.

| Conditions | What follows |
|---|---|
| At most three pixels, signed peaks allowed | [Every assignment is excluded](README.md). |
| Four pixels, reading 1, signed peaks allowed, exact printed b means | [One construction](fourfit/README.md) uses two below-reference peaks. The [extended screen](../fouredge/Signed.md) retains at most 95 signed allocations allowing printed rounding. |
| Four pixels, reading 1, nonnegative peaks, printed rounding allowed | **Exactly one ordered pair of five-mouse groups fits.** Which eyes take which dots is still ambiguous. |
| Same, but either printed tolerance is ±0.049 µV for both week-8 means or the net shift limit is 19.995 µV | No nonnegative fit survives either tightening. |
| Four pixels, reading 2, signed peaks allowed | No assignment survives the [extended subdivision](../fouredge/Signed.md). |
| Four pixels, one set of dots inside both readings, signed peaks allowed | No assignment survives. This additional requirement is a sensitivity test on one image. |

There are 6,070,680 ordered allocations across panels, with repeated use of the same 60 controls. The [earlier projection](README.md) at four pixels excludes all three panels other than Mdx. For Mdx, [the stronger check](../fouredge/proof.py) starts with 2,018,016 allocations. Under reading 1 and a nonnegative week-8 mean peak for every mouse, it keeps at most 111 after projection, 11 after accounting for gain order and one after subdivision. The [positive construction](fourfit/positive.py) attains that last pair with positive peaks in all eyes. This is an existence proof for the stated assumptions. It gives no frequency estimate.

**The last split needs uneven contributions.** For the nonnegative model at week 8, the [distance between the shares of the two signals](fourfit/Shares.md) must exceed 0.2044 in V. Restricting it to the earlier illustrative 0.181 excludes the last split. That ceiling comes from unrelated baselines. Original individual measurements would allow direct calculation.

## What to bring to a lab

The surviving construction needs opposing week-8 b mean displacements of 0.0499999 µV and a shift near 19.997 µV at week 12. Its largest cap discrepancy is about 3.99995 pixels. It also misses a separate estimate of one intermediate tick by about 4.09 pixels. Those extra digits characterize the numerical boundaries. They say nothing about the precision of the biological measurement.

First verify the original unrounded b changes, zero, accepted traces, eligibility and session or channel linkage. Recovering even one constraint could make the exercise unnecessary. The [separate peak-error example](Peak.md) explains why a different calibration assumption changes the conclusion. The three [external validation questions](../../../PLAN.md) still need independent same-eye evidence.
