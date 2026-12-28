# Match mouse weights, then challenge the result

**The dark side difference is larger at JAX. The light difference is larger in the Paris records. The Paris ordering is fragile.** The calculation below uses the same sampling rule separately in each archive. Differences in recording systems, timing, controls and ancestry remain. No animals are pooled and no difference is attributed to a laboratory or to disease.

Draw six distinct complete mice uniformly. Count an eye if its b-wave is at least 20% lower than its fellow. Each cell gives the chance of at least three such comparisons. Balanced assigns three right and three left index eyes uniformly. The gap is all right minus all left. D is the dark gap minus the light gap, in percentage points.

| Complete records | Dark right / balanced / left | Light right / balanced / left | Dark gap | Light gap | D |
|---|---|---|---:|---:|---:|
| JAX 4,035 | 23.10 / 11.96 / 4.78% | 11.26 / 12.63 / 14.07% | +18.32 | −2.82 | +21.13 |
| JAX control label 480 | 19.90 / 11.36 / 5.34% | 11.91 / 14.05 / 16.16% | +14.56 | −4.25 | +18.81 |
| Paris 60 current controls | 2.66 / 0.96 / 0.06% | 8.79 / 3.54 / 0.54% | +2.60 | +8.25 | −5.65 |

## Three ways to challenge the ordering

**Incomplete pairs.** Among the 4,595 [held JAX records](../../control/Holdout.md), 543 have only a complete light pair, 13 only dark, and four neither. With positive amplitudes each missing pair could qualify on either side or neither. Assign all unobserved dark pairs to the left and all unobserved light pairs to the right to minimize D, reversing those assignments to maximize it. Monotonicity gives sharp bounds of **+1.97 to +39.06 points** within this frame. This says nothing about records omitted before selection. All 60 [Paris controls](../../outside/README.md) have both pairs.

**Which block comes first?** A block means a JAX recording date or a named Paris panel. Choose uniformly among those with six or more mice, then draw six within one. D is +22.53 at JAX and −7.21 in Paris. Instead condition uniform draws on all six falling in the same block. This weights each block by its number of six-mouse subsets, giving +35.87 and −9.26. Paris dates are unavailable. Both archives include blocks of opposing sign. Starting with equal block weights, an adversary favoring every opposing block needs a maximum/minimum weight ratio of 5.61 at JAX or 9.08 in Paris to erase D. The critical ratio divides the larger sum of absolute block contrasts of one sign by the smaller sum for the other.

**Tail selection.** The largest of the four minimum smaller/larger ratios is 0.652, from Paris dark. Exclude mice outside this shared range in either condition. D stays positive at JAX (+11.43, 2,958 mice) but flips in Paris (+0.33, 53). All seven dropped Paris mice have extreme light responses, six qualifying on the right and one on the left. Capping their disparity at the boundary instead preserves all classifications. This outcome-selected deletion exposes sensitivity to composition. It does not correct the data.

## Replay

Run `python -B -S matched.py` and `python -B -S test_matched.py` with Python 3.10+. The optional `--root PATH` points to the directory containing `control/`, `outside/` and `outside-transfer/`. The [table](matched.csv) stores probabilities as fractions and gaps in points. The code inverts exact binomial moments of the hit count. Tests check direct subset enumeration, [equal-date](../../control/scenarios.csv) and [uniform Paris](../scenarios.csv) results, adversarial completions and clipping.

Derived separately from [IMPC/JAX](../../control/Sources.md), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and [Liber et al.](https://doi.org/10.12751/g-node.91g71z) via [published control ratios](../../outside/ratios.csv). The summary table is distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
