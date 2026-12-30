# Can one omission reverse the dark versus light contrast?

**Removing one hypothetical mouse in only one group cannot reverse the contrast at any displayed week, even at four pixels.** Removing one in each group can reverse it at weeks 8 and 12 within two pixels. Week 10 resists the two-pixel change if the error bars are SEMs of five bilateral means. Three pixels permit a reversal there too.

This checks the stability of a descriptive summary in [Shayan et al., Figure 4B](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/#F4). The contrast C is the difference in mean b-wave change from baseline, Vit D-15 minus Reg-2.3 in dark adaptation, minus that same difference in light adaptation. A positive value says which difference is larger. It cannot establish a change in an individual eye, an intervention effect or an adaptation mechanism.

## What the figure permits

These bounds use the first marker reading. [The two-reading check](../Influence.md) gives slightly lower week-12 floors. Each lower bound below allows every marker and shared endpoint tick to move four pixels. These conservative limits, rounded down in µV, do not use the SEMs or printed b means. With a single omission, four mice remain in one group and five remain in the other.

| Week | Full C | Remove one Reg | Remove one Vit |
|---|---:|---:|---:|
| 8 | ≥51.91 | ≥16.30 | ≥5.96 |
| 10 | ≥61.91 | ≥24.57 | ≥13.58 |
| 12 | ≥38.67 | ≥1.68 | ≥13.80 |

For each panel the retained mean pixel row lies between the means of the eight smallest and eight largest rows, expanded by the pixel tolerance. With no omission use all ten rows. The voltage difference is the Reg minus Vit pixel difference multiplied by the positive scale. Use the least favorable span between the two ticks for each adaptation condition.

The next table instead gives **particular feasible assignments**, in µV, when one bilateral mouse is removed from each group. The first and second numbers in each row use the same coordinates and differ only in membership. The week-10 lower bound applies to all feasible assignments at two pixels.

| Week | Allowed pixels | Before omission | After omission | Maximum absolute cap discrepancy, px |
|---|---:|---:|---:|---:|
| 8 | 2 | +79.554 | −2.894 | 1.941 |
| 10 | 2 | +90.133 | +10.371, every assignment ≥0.398 | 1.870 |
| 10 | 3 | +86.589 | −0.725 | 2.939 |
| 10 | 4 | +83.286 | −4.027 | 3.739 |
| 12 | 2 | +59.386 | −3.190 | 1.610 |

Cap discrepancies round up. Each example assigns the ten dots in each panel to five distinct bilateral slots. The same first slot can be dropped in both adaptation conditions and at all three weeks within each group. A slot is an arbitrary label. No mouse or eye was identified. The original five-mouse means, before deletion, determine the simulated mean ± SEM bars. Deletion does not refit those bars.

## Why week 10 differs at two pixels

Write μ for the mean pixel row of five pairs, d for the omitted pair’s mean, m for the mean of the remaining four pairs, and S for the original SEM. If the retained pair means are z, then

```
S² = (m−μ)² + Σ(z−m)²/20,     d = μ + 4(μ−m).
```

This follows by splitting the original sum of squared deviations into the omitted pair and the remaining four. In particular |m−μ| ≤ S.

1. **Dark Reg.** The two caps imply μ+S ≤ 1195 and S ≤ 11, so d ≤ μ+4S ≤ 1228. Removing the two highest pixel rows would require d ≥ 1229. The next most extreme pair leaves m ≥ 1173.125, including the full two-pixel latitude.
2. **Dark Vit.** Any omission other than the two lowest rows gives m ≤ 1161.5. Removing those two leaves five of eight markers at nominal rows ≤1156. Two must share one retained pair, whose mean is at most (1142+1156)/2 + 2 = 1151. If m exceeds 1164, this pair contributes at least 13²/20 to the second term in S². As S ≤ 18, the difference S−(m−μ) is at least 169/720 by factoring the difference of squares. Thus m ≤ 1164.5−169/720. The same upper bound holds if m ≤ 1164.
3. **Light.** The raw marker limits alone give a maximum Reg minus Vit gap of 25.25 pixels. The two charts have spans of 600 and 200 µV over a nominal 248.3 pixels. Even using the widest admissible dark scale in pixels and narrowest light scale, the lower bound is

```
(1173.125 − 1164.5 + 169/720) × 600/252.3 − 25.25 × 200/244.3
= 7362925/18491067 µV > 0.398 µV.
```

Discard this last exclusion if the caps do not represent five bilateral means or if the tolerance cannot be defended. These are assumed reading allowances and the extra three-pixel check was exploratory.

## Reproduce

Run `python -B -S omit.py` in this folder. [The checker](omit.py) uses exact fractions, including squared SEM comparisons. Each example meets both [caps and marker readings](../../../errors/centres.csv) and the [second dark marker reading](../../next/shayan/marks.csv) within its stated pixel budget. The predicted zero is within one pixel. The dark [printed b means](../../../mouse/means.csv) at weeks 8 and 12 are matched exactly. The filled rectangle’s stroke is not an extra mean measurement. See [error-bar assumptions](../../../errors/README.md).

At the two reversal weeks with printed means, the code shifts the dark markers to recover those means. Week 8 also shifts both dark ticks by 0.3 pixel and compresses the contrast between the omitted and retained Reg pair means. In all reversing assignments it pairs the two most favorable markers for deletion and pairs opposite ends of the sorted remainder. The week-10 nonreversing example instead uses the explicit pair lists in the checker.

Optional `python -B omit.py --figure ORIGINAL.webp` uses Pillow on the [native image](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp). The darkness centroids of both endpoint ticks in seven-column windows starting at x = 755 for dark and x = 1297 for light, within three rows of the rounded tick, agree with the calibration within 0.3 pixel. The image check verifies the hash and endpoint positions only. It does not independently identify animals or determine the meaning of the caps.
