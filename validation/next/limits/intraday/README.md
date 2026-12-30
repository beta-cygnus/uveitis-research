# Do apparent recording gains agree with a second signal?

**A nearly unchanged group mean can hide large within-eye changes.** In nine right eyes with matching rat report codes, the mean change in the derived peak was −0.06 µV. The mean absolute change was 22.33 µV. All nine individual ratios lay outside 1/1.10 to 1.10. The ratio absorbs physiology, timing, reference and signal quality, so it cannot by itself calibrate the electronics.

A practical test for an existing archive is to fit a multiplier using one response and challenge it with a second response from that exam. Preserve both peak times and account for the trial set and mark definitions. These public studies illustrate the test. Neither supplies an upper bound on gain or reader disagreement for Shayan, or an eye-level validation of uveitis.

[Source checks and replay](Methods.md) · [Trough example](Trough.md) · [What survives uncertain linkage](Matching.md) · [Human plan](Plan.md) · [Rat plan](RatPlan.md) · [Clinical comparison in birdshot uveitis](Birdshot.md)

## How much would have to change?

In this folder **D always means the signed peak above reference**, distinct from total variation used elsewhere in the project. Let A be the magnitude of the downward a-wave, B the b-wave measured up from that same trough and D = B − A the signed peak above reference. If the underlying responses were unchanged, a common positive multiplier g and a net shared offset u would give A₁ = gA₀ + u and B₁ = gB₀ + u. At a single stimulus with positive D at each visit, g = D₁/D₀ and u = A₁ − gA₀ always fit. A second readout makes this explanation testable.

| Source and same-eye channel | Pairs | Mean ΔB, µV | Mean ΔD, µV | Mean absolute ΔD, µV | D ratios outside reciprocal 1.10 |
|---|---:|---:|---:|---:|---:|
| Rat dark right, same alphanumeric code | 9 | −3.79 | −0.06 | 22.33 | 9 |
| Same report codes, left | 9 | −15.66 | −11.10 | 19.74 | 7 |
| Rat dark right, stable full header and photopic pages | 7 | −9.76 | −4.81 | 21.32 | 7 |
| Rat dark right, numeric suffix alone | 10 | +0.53 | +1.55 | 21.69 | 10 |
| Human photopic controls, same visit | 17 | −0.40 | −0.98 | 4.49 | 10 |

The rat rows overlap. The ten-code rule includes an uncertain record. Changing membership alone reverses the sign of the small mean b change. In the nine stable codes, the b mark came earlier in eight right and nine left eyes, with median −11 ms on each side. A pure vertical multiplier leaves the position of a fixed peak unchanged.

[One rat pair](Trough.md) would require at least 15.76 µV of mark error at one visit even with free gain. On the printed curves the specified ±4 ms window allows at most 14.78 µV in the required directions. One extra pixel of center uncertainty makes this comparison inconclusive.

## A check using flicker or the other eye

Each row asks whether one positive multiplier per subject could accommodate the listed unchanged readouts, with arbitrary common trough movement within each flash. The tolerance is a **hypothetical ±10% per endpoint at each reading**. We changed where the allowance enters the calculation. Numbers count participants or animals incompatible with the model.

| Linked responses | Allow 10% on derived D and flicker | Allow 10% on printed A, B and flicker |
|---|---:|---:|
| Rat, dark and light flash plus flicker, right | 7/7 | 6/7 |
| Rat, dark flash plus flicker, right | 3/7 | 2/7 |
| Rat, dark flash in both eyes, same alphanumeric code | 5/9 | 1/9 |
| Human, photopic flash and flicker | 2/17 | 0/17 |

Allowing uncertainty on A and B can give a much wider interval for their difference. In the human series, up to 12.08% per derived endpoint was needed for the two ratios to agree. A disagreement can reflect changes in either response, a changing peak or reference, unequal signal quality or a failure of common scaling. The two eyes also have distinct recording channels. Agreement cannot distinguish these possibilities or prove stability.

## What the human OCT overlap adds

Of 21 control records in the revised workbook, 17 have paired ERGs, 15 have paired OCT summaries, and **13 match on participant and eye**. Seven of those 13 D ratios lie outside the illustrative reciprocal 1.10 range. Only [aggregate human results](human.csv) are included. A small OCT change cannot certify unchanged retinal function or isolate gain. No injury scores or independent transparency grades accompany these measurements.

The human signs are recorded but the precise b-wave reference remains conditional. If B were already baseline-to-peak, the 1.10 check on B alone flags 8/17 instead of 10/17. Under ±0.05 µV rounding per printed human amplitude, the D-based count ranges from 8 to 10. [Methods and alternatives](Methods.md) document the remaining uncertainties.
