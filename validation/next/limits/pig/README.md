# Does the signal actually allow the required trough shift?

**The choice of mark changes the answer.** For the [same B416 right eye](../../pig/README.md), a time displacement of about 1.30 displayed ms at the later visit can restore unchanged effective input in the [previous model](../../calibration/bridge/Inputs.md). But it moves the last mark onto the rising side of the waveform. **If each alternative must be a sampled local minimum within ±4 displayed ms, unchanged input fails** under the same gain and amplitude assumptions. This holds even allowing for display rounding.

These two reports are from a minipig ocular safety study. They show how to question a measurement explanation. They cannot establish how an observer actually marked either signal, measure light transmission or set tolerances for [Shayan](../shayan/README.md).

## Evidence and decision

[Plan](PLAN.md) · [Numerical support](limits.csv) · [Exact checks](mobility.py). All eight archive a marks match displayed vertices precisely and are deepest within ±4 ms, allowing ties. Hold the voltage reference N and positive peak P fixed. With positive distances N−T and P−T, a deeper trough T increases both equally. Define δ as the **archived distance minus distance at an alternative mark**, on that waveform. Then the net shared offset is u = δ₁ − gδ₀ in later µV. The earlier and later marks can move independently except in the last row.

| Allowed alternative on each date | Upper u at step 6 for g = 1.10, µV | Unchanged input |
|---|---:|---|
| Neighboring vertex either side | 3.07 | Excluded |
| ±1 ms along the displayed lines | 5.14 | Excluded |
| ±2 ms along the lines | 22.39 | Feasible, even with a separate 8.5001… µV cap |
| ±4 ms, sampled local minima only | 6.13 | Excluded |
| Same signed displacement on both dates through ±4 ms, any point | 3.07 | Excluded |

The table uses the nominal display grid. “Local” means a sampled voltage no higher than **either** adjacent voltage. Compare both neighbors even at the search boundary. Ties count. There are five eligible vertices at the final later step, and even the most favorable falls short. Picking the deepest point in each window would leave all eight distances unchanged.

**Practical implication.** Check whether recorded coordinates must actually be extrema on the same processed signal. A timing window alone admits points that fail this rule. If the laboratory used different smoothing, sweeps or sub-sample fits, or the baseline or positive peak can move, use the source signals and the actual decision rule. The displayed lines alone cannot adjudicate those cases. The independent ±10% allowance must represent other uncertainties, avoiding double counting. With a [larger gain allowance](../../calibration/bridge/NoShift.md) the exclusion can disappear.

## Why the boundary is sharp on this display

Keep the earlier reference, 10% allowance on each positive magnitude, reciprocal gain cap G = 1.10 and slope limits K = 1 or ½. The printed b distances at step 6 require

```
u₆ ≥ 215.44 / 1.10 − g × 153.29 / 0.90 ≥ 84151/9900 µV = U.
```

The previous anchored curve model also needs this for brighter input. The shortfall is smallest at g = G because every tested δ₀ is less than 153.29/0.90. For genuinely redefined earlier curves the unchanged-input argument still holds. Do not extrapolate the brighter-input argument without rechecking the earlier shape constraint.

In [chart units](../../pig/audit/README.md), one vertical quantum is C = 500/163 µV and one ms spans 10.7 horizontal quanta. On the later step 6, moving right by 12 and 17 horizontal quanta reduces the archived distances by 2C and 4C respectively. The left side first reaches that amount later. No earlier shift can help since δ₀ ≥ 0. The first admissible **radius** on the displayed lines is therefore

```
[12 + (5/2)(U/C − 2)] / 10.7 = 27576613/21186000 ms ≈ 1.301643 ms.
```

Keep all earlier marks and move the four later marks right by that same amount. Their net offsets are 3.0675, 4.4902, 4.4902 and 8.5001 µV. The [fixed-input construction](../../calibration/bridge/fixed.py) supplies one common earlier profile. The checker verifies all 16 magnitude bounds, slope limits and curve shapes jointly at g = 1.10.

* **Vertices only.** The first three neighbors cannot supply U. Moving all later marks by four vertices (+1.589 ms) fits at g = 1.09 with maximum offset 12.27 µV. This relaxes the separate cap. A cap of exactly U would force g = 1.10 and u₆ = U, impossible on this integer grid because 10U/C is not integral.
* **Reverse convention.** Calling the displacement the change *added to* the archived amplitudes instead reverses u. A step-6 earlier-only change of +1.103 ms on the displayed lines then suffices at G and cap U. This is a different perturbation. The local-minimum exclusion survives either sign.

See [resolution and source replay](Resolution.md). Derived results from the Czech Academy of Sciences, Institute of Animal Physiology and Genetics, [Full-field electroretinography data](https://doi.org/10.5281/zenodo.15130305), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Associated study](https://doi.org/10.1167/iovs.66.1.48).
