# How much separate error at the peak would change the answer?

**At a gain ceiling of 1.10, about 3.15 µV per date can change which explanations survive.** At 3 µV the corrected week-8 peak contrast stays positive for every brighter control assignment. At 4 µV we can construct an example with identical corrected group changes in both waves at weeks 8 and 12. This result needs the stated chart, matched traces, two-wave convention and hypothetical baselines. It supplies no measurement of accuracy or retinal recovery in the study.

**The lab decision.** Preserve the reference and the positive peak as well as the trough. If the archive contains alternative accepted marks or repeat reads of the same trace, compute the absolute change in peak relative to reference. Review the same accepted trial set and the signs across both groups and dates. A single difference over 3 µV does not establish a coordinated error. A change between two readers is not an error against a known truth. Use the lab's original values and uncertainty limits before applying this reasoning.

[Try your own paired records](../threshold/README.md) · [Analysis record](SidePlan.md) · [Control sides](Paired.md) · [All 96 cases](peak_floor.csv) · [Independent enumeration](fouraudit/README.md) · [Previous net-shift calculation](README.md)

**What happens in one independent exam?** The [stored trial comparison](peakmarks/README.md) changes P by at most 1.56 µV when the highest of three neighboring samples replaces the original mark. Holding time fixed and dropping one trial at a time gives a minimum covering radius of 3.33–8.67 µV across four signals. Those alternatives overlap, and no such trial exclusion was established in Shayan. This suggests checking accepted trial membership first.

## Which errors are allowed?

Let a be the positive depth of the a-wave trough below pre-flash reference. Let b run from the same trough to the b-wave peak. The signed peak P = b − a removes the shared trough. For each eye at a date the adjusted values are

```
a* = h (a − u)
b* = h (b − u − e)
P* = h (P − e).
```

Here h is the reciprocal recording gain in [1/G, G], fixed to 1 at baseline. The additive trough term u affects both amplitudes. The extra term e changes the signed peak and is bounded by E in either direction **on each date**, including baseline. The limit applies once to P. It is not a separate allowance for each amplitude. If a baseline convention also changes a, the corresponding u must account for that effect.

The lower bound allows arbitrary trough terms and a separate h in every eye. The constructed upper bound uses one fixed gain per group and limits |u| to 20 µV **per date**. The [earlier fixed-gain result](README.md) limits the **net** trough term after combining baseline and follow-up, and does not include e. The worksheet's shift field is for that net model. Do not enter E there.

## What survives?

The outcome is V minus R in adjusted mean change from baseline, in µV. The rows below allow both readings separately plus the stated displacements of dots and axis endpoints. We preserve the printed week-8 b means up to rounding. A positive floor excludes agreement even without using the plotted SEM. A nonpositive floor is inconclusive.

| G | Pixels | Floor with E = 0 | With E = 3 | With E = 4 |
|---:|---:|---:|---:|---:|
| 1.05 | 4 | 46.3560 | 34.3488 | 30.3464 |
| 1.10 | 2 | 16.5213 | 4.4940 | 0.4849 |
| **1.10** | **4** | **12.6344** | **0.6071** | **−3.4020** |
| 1.119 | 4 | 0.1711 | −11.8668 | −15.8795 |
| 1.12 | 4 | −0.4798 | −12.5184 | −16.5312 |
| 1.15 | 4 | −19.7849 | −31.8436 | −35.8631 |

Floors round downward. The gain range at 1.10 is approximately 0.9091 to 1.10. Increasing to 1.12 already removes this exclusion at four pixels, with no added peak error. The values 1.119 and 1.12 probe the numerical boundary. None is an equipment specification. The [separate source review](../Gain.md) found no transferable gain ceiling.

## Lower bound

For a fixed chart, the contrast including the errors is affine in each h. A minimum occurs at endpoints H = G or L = 1/G. Let n and m count H among the ten eyes in R and V. Each panel and reading has 121 count pairs. We check each as follows.

1. Use groups of five distinct mice each from the same control panel. For baseline P the coefficients are 1−h in R and h−1 in V. [Dynamic programming](peak_floor.py) visits each mouse once, leaving it out or assigning both eyes to one group with zero, one or two H values. For one H, take the cheaper orientation. Retain the smallest baseline sum at each group size and count pair. The state therefore covers every one of the 6,070,680 ordered group assignments across four panels. A one-eye rounding deviation in P is at most 0.01 µV and its fellow-eye deviation is opposite. Only mixed-gain pairs affect the sum. Subtract at most (H−L) × [min(n,10−n)+min(m,10−m)]/1000 from the contrast.
2. For the a changes, pair the larger h with the smaller R or larger V value. Use favorable dot endpoints and a common axis for both groups. The resulting linear fraction is monotone or constant in each tick separately with positive denominator. Check all four tick corners.
3. For b, use each signed printed mean plus favorable rounding, weighted by that group's mean h. If n eyes have H, the correction to a weighted mean is (H−L)/10 times the sum of their centered b changes. Sorting chooses the most favorable n. Shifting each ordinate by at most d pixels changes that centered sum by at most 2d n(1−n/10) pixels. Multiply by the largest voltage per pixel. Apply the same argument to m. Independent optimization of the chart terms can only widen the admissible set.
4. A per-date peak tolerance E can reduce the contrast by at most E × (2 + mean h in R + mean h in V). Minimize the margin and its ratio to that factor separately. At G = 1.10 and four pixels both minima use Mdx, reading 1, n = 10 and m = 0. [Separate code](fouraudit/peak.py) checks 968 combinations by enumerating intact groups.

## An example within 0.00001 µV of the lower bound

[The construction](peak_fit.py) uses ranks 5, 3, 14, 12, 6 in R and 8, 13, 10, 7, 2 in V from the Mdx wild-type controls. At both follow-ups set h to 1.10 in R and 1/1.10 in V. In R set e to +E at baseline, −E at week 8 and zero at week 12. Use opposite signs in V. Solve week 8 for E and use the same reference values for week 12. In R the three trough terms u are approximately −17.061, +3.198 and +17.061 µV. In V their signs reverse. The equivalent net shifts are approximately +18.71 and −21.97 µV at week 8 and +32.57 and −35.83 µV at week 12 in R and V respectively. These are deliberately coordinated errors. The separate error here acts on b alone. A change to the common voltage reference could also change a.

The example uses the first reading, all dots, shared endpoint ticks, transcribed zero, printed rounding and both SEM caps. It translates the week-12 a dots from a prior constructed position by about 5.05 pixels. The final distances are checked **against the original reading** and are less than four pixels. It meets both corrected wave equations and keeps measured and adjusted a, b and P positive for every orientation of the control sides. No week-10 or simultaneous two-reading assertion is made.

The required E lies between 3.1514529 and 3.1514579 µV for this model. The decimals bound a calculation only. The four-pixel tolerance, gain range, baseline panel and opposite error directions were selected for a sensitivity analysis. They cannot establish an error distribution, a biological effect, an eye match or a significance test.

Run `python -B -S peak_floor.py` and `python -B -S peak_fit.py` in this folder. Add `--archive PATH_TO_ZIP` to the second for a comparison with the original control data. The examples and table adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Other inputs are the [Shayan chart readings and reported changes](../Contrast.md).
