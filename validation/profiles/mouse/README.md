# Can the mouse control test reveal a known response reduction?

**The same imposed 25% reduction was detectable in 45 of 119 eligible eyes with the lower four flash levels and none of 119 after shifting one step brighter.** This uses 10% per-peak tolerance and allows effective input to move either way. The failure to rule out an unchanged scale in the other eyes cannot establish preservation.

These are real control-eye response profiles with a **digital change to two amplitudes**. There are no repeated visits, measured changes in ocular transmission or uveitis observations. The analysis tests a reporting method. It cannot estimate how often function was lost, assign a structural cause or establish an optimal flash protocol.

**[Offline mouse demonstration](../../../Mouse.html)** · Open the saved page locally. At the initial 25% setting, compare the profile with the matched single pair. Try 75%, then select **Same or higher**. The table shows when apparent reversals depend on the allowed light direction. The [regeneration timing plan](Timing-plan.md) covers this page’s calculation.

[Plan published before calculations](https://github.com/beta-cygnus/uveitis-research/blob/9d053a991a9a0569011bf0be2e3754864c7940d8/validation/profiles/mouse/PLAN.md) · [Source and licence](Source.md) · [Signal definition](Signal.md) · [All order and eye-pair counts](orders.csv) · [All detection counts](detection.csv)

## What changed our interpretation

* [Threshold comparison](Threshold.md) · In the primary split, matching the per-peak error allowance let one pair reproduce every one of the 45 flags. The apparent benefit over the 20% rule came from the cutoff.
* [Fixed roster and omissions](Stability.md) · The eligible eyes were the same in both splits. Restricting to the 108 eyes eligible even at zero error leaves 35 versus zero at 10%. Neither comparison identifies a superior protocol.
* [Exact response limits](Frontier.md) · In a post hoc stress test at a larger 75% digital reduction, **37 of the original 45 lower-split flags disappeared** because the revised peaks could fit by reversing the input direction. Fifteen other eyes became newly incompatible. If independent records justify same or higher effective input, all 119 fail at 75%. The nominal labels themselves are known here. The unrestricted model deliberately withholds that information to test an optical ambiguity.

## From source records to a controlled comparison

Use 60 wild-type control mice from four current panels in [Liber et al.](https://doi.gin.g-node.org/10.12751/g-node.91g71z/). Each eye has five dark-adapted b-wave amplitudes at log strengths −3.7, −2.7, −1.7, −0.7 and +0.3. The lower split uses levels 1–4. The upper split uses 2–5. They overlap. In the first simulation the modified positions are 2 and 4. In the second they are 3 and 5. These are two different digital changes to the same original series.

Within a split, call the four readings a, b, c, d in ascending strength order. Compare X = (a, c) with Y = (b, d). Y's nominal flashes are ten times the corresponding X flashes. They all come from the **same series**. For the simulation only, multiply b and d by 0.75. Ask whether a single nondecreasing response curve with an unchanged vertical scale can still fit. The [general solver](../profile_bounds.py) and [direct inequalities](cross.py) agree. The order shift is a mathematical representation of different nominal flashes within one recording series.

## Unmodified data at 10% tolerance

All 120 eyes pass internal ordering within X and Y in each split. For the primary split, 119 allow only the nominal direction and one allows neither. For the upper split 117 allow only the nominal direction, two allow both and one allows neither. Thus the nominal direction does not fit universally. This observation limits any interpretation of model rejection on a real archive.

Only eyes permitting the nominal order before perturbation enter the detection comparison. In the primary split 46 of 120 exclude an unchanged scale after perturbation, but one was already incompatible. The correct numerator for new detections is 45. Every eligible eye at every tested tolerance admits the known 0.75 scale when using the nominal order.

## After applying the 25% reduction

A detection means **the original scale of one is incompatible** with the allowed input shifts and error bound. It says nothing about the mechanism. The single-pair comparison is a measured drop of at least 20% from c to 0.75d. This different rule ignores the error allowance.

| Split | Per-peak tolerance | Eligible of 120 | Exclude unit scale, either direction | Exclude unit scale, same or higher input | Single brighter pair, ≥20% drop |
|---|---:|---:|---:|---:|---:|
| Lower | 0% | 108 | 105 | 105 | 17 |
| Lower | 5% | 119 | 99 | 99 | 27 |
| **Lower** | **10%** | **119** | **45** | **45** | **27** |
| Lower | 20% | 120 | 1 | 1 | 28 |
| Upper | 0% | 108 | 50 | 63 | 0 |
| Upper | 5% | 119 | 7 | 25 | 0 |
| **Upper** | **10%** | **119** | **0** | **4** | **0** |
| Upper | 20% | 120 | 0 | 0 | 0 |

**Count animals as well as eyes.** At 10% there are 59 mice with both eyes eligible and one with a single eligible eye in each split. In the primary comparison 29 mice had no detection, 16 had one and 14 had two. The other eligible eye was detected. In the upper split all 59 complete pairs had no detection allowing either direction. Restricting to same or higher input gives two bilateral detections and 57 mice with neither.

| Current panel | Lower split, either direction | Upper split, either direction | Upper split, same or higher |
|---|---:|---:|---:|
| DMDnull | 8/24 | 0/24 | 0/24 |
| Mdx | 12/32 | 0/32 | 0/32 |
| Mdx2cv | 15/31 | 0/31 | 4/31 |
| Mdx5cv | 10/32 | 0/32 | 0/32 |

The separate older Mdx52 control panel gives **0/12** and **1/12** allowing either direction in the lower and upper splits. Restricting to same or higher gives 0/12 and 3/12. These six mice do not reproduce the ordering of the two aggregate counts above. No universal choice of levels follows.

## Practical decision

**A matched threshold removes the apparent gain.** In an exploratory comparison, testing only whether 0.75d/c is strictly below 9/11 gives the identical 45 eyes at 10% tolerance on the lower split. The 18 additional flags compared with the 20% rule come from a different cut point. This evidence does not support a claim of superior detection by the profile model.

Before making a claim about preserved function, inspect the actual strength range and state why the input direction and error allowance are defensible. Keep failures of the initial order test separate. Recheck the same eligible eyes with a simple comparator using an equivalent error bound before attributing a difference to profile complexity. A clearer image alone cannot establish a higher retinal input.

## Reproduce

From the repository root with Python 3.11 or later, run the following without optimization.

~~~text
python -B -S validation/profiles/mouse/source.py
python -B -S validation/profiles/mouse/cross.py
python -B -S validation/profiles/mouse/transfer.py
~~~

The [transfer script](transfer.py) compares two parsers, exact fixed-scale decisions, fitted ranges, all paired label classes and eligibility-restricted detection counts. The 96 order rows cover six groupings, two splits, four tolerances and two scales. The 48 detection rows pair the scales. The “current” rows aggregate the four panels and must not be added to them.

In `orders.csv`, `forward` and `reverse` mean only that direction. `both` includes a tie at equal input. `neither` requires internal order to pass first. Pair fields give unordered combinations of the two eye labels. In `detection.csv`, `either` allows q from 0.1 to 10, `nominal` from 1 to 10 and `peak` uses the single brighter pair. Mouse columns ending in 0, 1 or 2 count **bilaterally eligible** mice by number of hits. Single eligible eyes are reported separately.

The normalized profiles and numerical summary tables adapt [Liber, Barboni, Aoki, Kremers and Vaillend](https://doi.org/10.12751/g-node.91g71z) and are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include control selection, normalization, the two digital comparisons and aggregation.
