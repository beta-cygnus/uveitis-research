# Could the plotted dots and error bars rule out these gain patterns?

**The four-pixel test still permits a constructed explanation at both visits.** Each example uses one gain per mouse per visit, shared by both eyes and both waves. The starting control groups stay fixed across dates. The gains may change with the date. All final a magnitudes and baseline-relative peaks are positive before and after adjustment.

These are deliberately selected assignments of anonymous points. **No observed eye links connect the chart, the dates or the control records.** This test addresses the limits of the plotted summaries. It does not estimate animal-level variability in Shayan, identify a recording artifact or test a treatment effect.

| Control panel | Week | G | Largest variation | Absolute shift, µV | Smallest a or P, µV | Largest cap mismatch, px |
|---|---:|---:|---:|---:|---:|---:|
| DMDnull | 8 | 1.20 | 0.119288 | 18.648 | 61.53 | 3.833 |
| DMDnull | 12 | 1.20 | 0.119796 | 19.634 | 89.84 | 3.761 |
| Mdx | 8 | 1.15 | 0.126360 | 17.826 | 5.53 | 3.914 |
| Mdx | 12 | 1.15 | 0.126270 | 18.559 | 26.85 | 3.978 |

Variation is the larger of the two groups' total variations between the normalized contributions of the ten eyes to final a and P = b−a. The actual multiplicative gains in these examples range from 0.83368 to 1.19928 in DMDnull and 0.86994 to 1.14934 in Mdx. The extrema are rounded. Some matches approach the chosen limits closely, including a cap within 0.023 pixel of the boundary. There is no claim of robustness to smaller allowances.

The [three-date check](../third/README.md) adds week 10. It tests which conclusions survive if each animal must retain one gain across visits.

## What was compared

The [Shayan author manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) specifies individual eye dots and mean ± SEM from five bilateral mouse averages in Statistical Analysis (P18) and Figure 4 (P41). Results P21 reports the [dark-adapted b changes](../../../../mouse/means.csv) to one decimal place. We use the printed values exactly as candidate means. The underlying unrounded values are unknown.

* Use dark-adapted a and b changes at weeks 8 and 12 in [Figure 4B](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp). Treat a as a magnitude. In the [first reading](../../shayan/marks.csv), move all a dots down 3.65 pixels in R and up 3.65 in V. Move both a-axis ticks up 3.5 pixels. Keep b ticks fixed and translate all b dots in each group together to match the printed mean, by less than 0.35 pixel. Both groups share one pair of ticks per wave and week. Check the implied zero against the [transcribed zero and caps](../../../../errors/centres.csv). These checks use vertical coordinates only.
* Use each of the ten dots once per group, wave and date. In the script each digit indexes an ascending pixel row, starting at zero. Adjacent digits form one hypothetical bilateral pair. The four strings per date supply R a, R b, V a and V b in the same synthetic slots. No horizontal jitter or rank is used to infer actual identity.
* For the five pair averages mᵢ in pixels, set SEM² = Σ(mᵢ−mean)² / 20. Compare the predicted mean minus and plus SEM with the two transcribed cap ordinates. Both differences must be strictly below four pixels in magnitude. The script checks squared inequalities with exact fractions. The printed distances use a square root for display only. The test does not constrain bar widths, reproduce the authors' inferential tests or fit week 10.

## How the construction works

Use the [control panel](../scales/README.md) at +0.3 log cd·s/m². Give both synthetic eyes the mouse's bilateral starting means. Mdx uses R ranks 3, 5, 6, 7, 15 and V ranks 2, 10, 11, 12, 14. DMDnull uses R ranks 1, 2, 4, 6, 11 and V ranks 3, 5, 7, 9, 12. The latter differs from the [means-only example](README.md). Add the assigned dot changes to these starts.

Choose a common corrected peak change per date. Starting from reciprocal gain 1/G+0.0005, increase each mouse's reciprocal gain up to G−0.0005 in the order defined by the script until the target is reached. The ordering favors offsetting the a contrast for a trial shift of 19.95 µV. Solve for the actual net shift u with +u in R and −u in V. Subtract that signed term from both measured amplitudes before scaling. Recheck equality of the two corrected mean changes separately for a and b.

Run `python -B -S dots.py` here, or `python -B -S dots.py --root PATH` with the repository root. The [standalone verifier](dots.py) needs only the four linked CSV inputs and the Python standard library. It checks selected examples, without counting or ranking all possible assignments. Control summaries adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) through averaging, reassignment and sensitivity calculations.
