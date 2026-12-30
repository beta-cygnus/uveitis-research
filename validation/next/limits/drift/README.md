# Could one recording gain per group explain every Shayan visit?

**Only under sensitive assumptions.** Holding each group’s gain fixed across weeks 8 and 12 fails at the nominal chart coordinates, even without a cap. With the [printed b means](../Contrast.md) retained to rounding and ±2 source pixels, a fit would require a reciprocal gain ceiling **above 2.46** if the starting mean peaks were nonnegative. But at ±4 pixels a constructed fixed multiplier of 1.20 works. If gains may move together across dates, an explanation can work even at the nominal coordinates.

**Decision for a lab.** Verify whether session, channel and acquisition records justify a multiplier that is fixed across visits, a stable ratio between groups, or neither. Check week 10 alongside the two emphasized comparisons and retrieve the absolute week-0 peaks. The statements below concern a group mean contrast in a derived voltage, not individual recovery, mechanism or a treatment test.

## What removes the missing baseline?

For [Shayan et al., Figure 4B](https://doi.org/10.1016/j.exer.2026.111312), let r and v denote each group’s change from week 0 in the dark peak P = b − a, with a expressed as a positive magnitude. This requires a common reference, trough, trace set and averaging weights. Use all five bilateral averages per group with a stable reference roster. Assume no other additive errors. XR and XV are the unknown starting mean peaks of Reg and Vit. The corrected changes can be equal at a visit if

```
(XV + v)/gV − XV = (XR + r)/gR − XR .
```

A shared trough term cancels. The true common change may vary by week. Write q = gV/gR. With gains fixed across dates, all visits need the **same** value

```
v − q r = (gV − 1) XV + (q − gV) XR .
```

Subtracting weeks removes the unknown right-hand side. In the first nominal reading r8 − r12 = −12.54 µV and v8 − v12 = +1.67 µV. The second gives −12.14 and +1.75. No positive q works. This is a statement about plotted means alone.

## What survives reading uncertainty?

At ±2 pixels r12 − r8 stays positive. Maximizing (v12 − v8)/(r12 − r8) over both panels’ corners, retaining the same ticks across arms, gives the following **separate** limits for two readings of one figure. Week 10 has only chart means. Its interval includes the same projected value at the limiting q.

| Reading | Largest q, weeks 8 and 12 or all three | Reciprocal ceiling G must exceed 1/q for nonnegative starts |
|---|---:|---:|
| 1 | 186061/466646 ≈ 0.39872 | 2.5080 |
| 2 | 15253/37633 ≈ 0.40531 | 2.4672 |

The week-8 left side is positive and q < 1. To make the right side positive with nonnegative starts, at least one coefficient must be positive. In particular gV > 1 **or** gV < q. In the latter case the Reg multiplier is below one and 1/gV > 1/q. Thus the reciprocal ceiling G must exceed 1/q, whether the multiplier goes up or down. The trade-off does not identify which multiplier changed or in which direction.

The 1.10, 1.15 and 1.20 caps all fail at ±2 even without assuming positive starts. With G = 1.20 it would take at least **1.02 µV** of additional net error per group and date in the worst direction to remove the two-visit projection conflict, or **1.81 µV** with week 10 included. These are necessary lower bounds on an allowed maximum. A shifted positive peak, reference or sample composition can matter even when a trough cancels.

**Fragility at ±4 pixels.** A constructed common contrast of 81.675 µV across all three visits works on each reading separately. With hypothetical starting means of 100 and 508.375 µV, one common multiplier of 1.20 then erases the contrast. The construction preserves printed b to rounding and the plotted mean ± SEM caps, without identifying any real eyes. Treating printed b as exact removes this common-gain solution with lower bounds of 0.0835 or 0.1690 µV on the discrepancy. Requiring one set of marker positions within ±4 of both readings removes the solution by just 0.054 µV even with rounding. These are stricter variants of the model and apply only to **one constant gain shared across groups**. Chart-only b values also weaken the two-visit test. [Cap checks](caps.py) · [Witness](witness.csv).

## What if gains vary by date?

* **Same gain in both groups at each date.** At G = 1.20 and ±2 pixels, the starting mean peaks must differ by at least 426.89 µV. This follows from v − r = (g − 1)(XV − XR). Without an upper bound on that imbalance, a common gain can vary across weeks to reproduce every positive contrast.
* **Fixed ratio q, changing gains.** The same assumptions require a starting imbalance of at least 18.21 µV for the two visits and 30.66 µV for all three. The available data do not rule this out. On the first nominal reading, assign XR = 338.79 µV and XV = 517.83 µV. The Reg gains can be 1.000, 0.8333 and 0.9222 at weeks 8, 10 and 12. The Vit gains can be 1.200, 1.000 and 1.1066. The exact ratio remains 1.20. [Both examples](moving.csv) use hypothetical starting means. They establish feasibility only for the derived peak.

An explanation for both conventional waves would additionally need the [joint test](../jointcheck/README.md). A changed eye roster or a changed week-0 reference breaks the temporal condition. [Methods](Method.md) · [72 sensitivity settings](ratios.csv).
