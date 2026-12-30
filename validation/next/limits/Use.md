# Check a two-group ERG comparison offline

Save [Waves.html](../../../Waves.html) locally and open the file in a recent browser. No installation, data upload or web service is needed. Keep identifying information and individual traces outside the calculator. [The individual-eye view](Eyes.md) uses only local animal codes and previously accepted amplitudes. The group view prints the entered means. The individual views omit the input rows when printed. Keep all printed summaries local.

**First try “Illustration · gain varies by eye”.** The group model says 4 µV is required even though the extra marking shift is zero. One gain per group can be a poor description of an archive. The [two versions of the same fictional study](handoff/README.md) show why retaining individual profiles matters.

## Group means

1. Choose one existing comparison, two groups, a reference and a later visit. Save the original interpretation. Use the same fixed roster and weights across visits, and the same accepted traces, convention, flash, adaptation and pre-flash reference for both waves. Average at the original analysis unit. If the lab weighted two eyes within a mouse, preserve that rule. Do not join by row position or response size.
2. At each visit enter **absolute positive amplitudes in µV**. Use a = baseline to trough magnitude and b = trough to the b-wave peak. The signed peak relative to baseline is P = b − a. A trough change cancels in P if the baseline and b marker stay fixed. A nonpositive P is allowed. Missing records, changes from baseline and arbitrary zero placeholders are unsuitable inputs.
3. Choose the gain ceiling G ≥ 1 and the net trough allowance U ≥ 0 **before** interpreting the output. Use technical records and [waveform checks](repeat/README.md) if they exist. Example limits are hypothetical. The permitted relative recording gain is 1/G to G, so G = 1.2 permits 0.8333 to 1.2. It does not describe symmetric percent error.
4. Compare separate gains with a single gain for both groups. Both waves in a group share the same gain and signed net shift. Inspect the minimum fit. Save the assumptions and conclusion locally. If actual recording gains could differ across eyes, check the original profiles before attributing an apparent shift to a trough.

## Read the result

| Result | Implication | Next retrospective check |
|---|---|---|
| Compatible or on the boundary | Some permitted correction makes the groups agree in both changes. | Check whether the example gain and shifts are credible under the archived setup. A possible explanation need never have occurred. |
| Over limit | Equal changes would require a larger allowance in this model. | Review the actual troughs, b markers, exclusions and variability across eyes. A minimum is conditional on the gain and aggregation model. |
| No gain fit | The peak comparison alone rules out this gain range. | Increasing a common trough allowance cannot fix the peak. Check the voltage reference, gain assumption, roster and dates. |

One date pair is checked at a time. Multiple successful fits do not guarantee a common explanation across dates. See the [fixed-gain test](drift/README.md) and [shared-reference check](Joint.md). The worksheet uses exact decimal inputs and rounds displayed values. It does not estimate treatment effects, confidence intervals, error rates or visibility.

## Reproduce an example

* **Shayan** uses [published changes](Contrast.md) with an [independent, hypothetical five-mouse split](alloccheck/README.md). Group 1 is Reg, group 2 Vit. For week 12 with separate gains at G = 1.15 the minimum is about 40.58045 µV. A limit of 40.58 fails before rounding and 41 passes. One gain for both groups cannot fit. Week 8 fails at this split even with separate gains. Neither example supplies Shayan's missing baseline values.
* **Bristol** uses [Ou et al.](clinic/README.md) in diabetic retina, with controls first. At G = 1.20 a day-0 comparison with day 180 needs about 6.335 µV. Starting at day 45 instead rules out the same range. This second reference was selected after looking at the chart. At day 0 the final peak contrast can change sign under digitization stress. Use the original record if available.
* **Same response** is a synthetic zero-error check. **My group means** clears the form. The worksheet accepts plain decimals with a period and at most 32 characters per value. Clear or reload to reset. No values are saved by the application.

## Why the minimum is exact for these inputs

Write R and V for the groups, 0 and 1 for the visits, and x and y for inverse gains. A corrected change in R for wave w is `x(w_R1 − u_R) − w_R0`. Here u is a net term on the later recording scale. For a simple error at each visit it is `e₁ − g e₀`. The allowance applies once to the change. Both corrected final amplitudes must be nonnegative. Set L to the smaller of a and b at the later visit in each group.

The peak condition is `y P_V1 − x P_R1 = P_V0 − P_R0`. Search inside the box [1/G, G]² with x = y when required. If the condition is impossible, stop. Otherwise set `M = y b_V1 − x b_R1 − (b_V0 − b_R0)`. Then `y u_V − x u_R = M`. For a candidate U each u ranges from −U to the smaller of U and L. Solving these two interval bounds gives

```
U(x,y) = max( |M| / (x+y), (M − y L_V) / x, (−M − x L_R) / y ).
```

On each region split by M = 0 and the two saturation boundaries, the active expression is linear-fractional with positive denominator. Its extreme occurs at a vertex. The [exact solver](core.js) checks the intersections, including a point, line or full-box peak condition. It reconstructs both corrected changes and checks equality before reporting. The [separate implementation](testdata/generate.py) and [cross-check](differential/check.py) use synthetic cases including negative peaks.

## Example credits

The Shayan changes are summaries of [Figure 4](https://doi.org/10.1016/j.exer.2026.111312). The example starting values average bilateral wild-type controls from [Liber et al.](https://doi.org/10.12751/g-node.91g71z), then form two means and impose hypothetical changes. The derived control summaries retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Further provenance is in the [control scale notes](scales/README.md). Ou values are rounded readings from [Figure 1](https://doi.org/10.1111/jcmm.15016). No source study endorses this worksheet.
