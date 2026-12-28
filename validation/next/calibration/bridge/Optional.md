# Independent check at unchanged input

**Removing all between-strength shape constraints changed none of the 176 minimum-offset results.** Of 11 right eyes × 4 allowances × 4 gain restrictions, 79 had a finite minimum. In the other 97, even arbitrary shared shifts could not fit both waves at the specified gain and reading limits. Comparing each minimum to six offset bounds reproduced all 1,056 entries of [the unchanged-input table](unchanged.csv).

This is stronger than agreement at those six offsets. It covers *any* offset bound for these eyes, allowances and gain restrictions at unchanged input. It does not cover other tolerances, unequal effective inputs or other cohorts. The 176 settings reuse [11 non-uveitis records](../../pig/Source.md). No individual offset, gain or reading uncertainty was calibrated.

## A boundary worth keeping exact

At 10% allowance, B416 with gain fixed at one cannot fit both waves even with arbitrarily large shifts. At step 4 the b magnitude requires a shift of at least `289.11/1.10 − 221.87/0.90` µV. The a magnitude requires at most `45.81/0.90 − 41.99/1.10` µV. The first exceeds the second.

Allow gain between 1/1.10 and 1.10. The step 6 b magnitude now requires at least `215.44/1.10 − 1.10 × 153.29/0.90 = 84151/9900` µV. A single solution fits all four steps at that bound. The exact value exceeds 8.5 µV by 1/9900 µV, a computational distinction far below the printed resolution. Expanding the reciprocal gain cap to 1.15 permits zero shift.

## How the check works

Hold effective input fixed at each dark step 3–6. A printed magnitude `y` admits fitted values in `[y/(1+e), y/(1−e)]`. Let `X` be the fitted baseline value at one step and wave, `r = 1/g` the shared inverse gain and `hᵢ = r uᵢ` the scaled shift shared by both waves at step i. Keep X in its baseline interval. For later bounds L,H impose `r L ≤ X + hᵢ ≤ r H`.

At step 3 both dates' b-minus-a intervals are strictly positive even at 20%. Because the shift cancels, r equals the ratio of the two fitted differences and is positive and bounded even without a gain cap. The script checks this prerequisite. With [log-slope cap one](../../pig/smooth/PLAN.md), adjacent underlying magnitudes can differ by at most the corresponding strength ratio. For a, impose nondecreasing order. For b, try all four peak positions with ties allowed. These are linear constraints. Repeat with neither order nor slope constraints.

For a candidate D maximize z subject to `z ≤ D r − |hᵢ|` at every step by imposing both signs. Start at D = 0 with z free. A feasible point gives the next candidate `D = max |hᵢ| / r`. At convergence the verified point has z = 0. An exact nonnegative combination of constraints gives `z ≤ 0`, excluding every smaller offset bound. An impossible branch instead requires a proof of `0 ≤ −1`. Take the least minimum among feasible peaks.

## Offline replay

From this directory, run `python -B optional.py` in an environment with highspy and NumPy. Tested with highspy 1.12.0 and NumPy 2.3.5. HiGHS proposes bases or dual supports. The [rational certificate helpers](../records/lp_audit.py) verify the evidence with fractions. Failure to obtain an exact certificate stops the check. This optional script reads [printed amplitudes](../../pig/printed.csv) and compares against the table only after solving. It adds no dependency to the standard checks.

## Spot checks on both sides of unchanged input

Run [`python -B endpoints.py`](endpoints.py) in the same environment. For B416 at K = 1, 10% allowance, reciprocal cap 1.10 and U = 84151/9900 µV, this separate linear program keeps all eight input knots, forces equality at ties and uses gain times each latent magnitude as a variable. At each ratio it checks all eight b peak positions with exact certificates. The exact dimmer endpoint 2517839/6496611 and ratios 0.38757, 0.5, 0.75, 1, 1.5, 2 and 2.6142 fit. Ratios 0.38756 and 2.6143 fail. These discrete checks support the [dimmer](dimmer.py) and [brighter](brighter.py) calculations. The continuous interval claims rely on the separate proofs.
