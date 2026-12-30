# Does the dark b-wave separate the two groups more?

**Yes on the absolute voltage scale, in this particular pair of cages.** The difference between the two group contrasts is approximately +80.6 µV at week 8 and +60.4 µV at week 12. A change of scale can alter the ordering. The absence of individual baseline amplitudes prevents a direct comparison of fractional changes. [One cage per diet](Assignment.md) prevents separating diet from cage-specific trajectories.

## Direct comparison

[Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312) display change from week 0. In [Figure 4B](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp) the dark and light recordings use different stimuli, 24.1 and 25.6 cd·s/m² respectively. For each, take mean change in Vit D-15 minus mean change in Reg-2.3. Call these D and L. Compare them **directly** with C = D − L. Separate tests for D and L cannot answer whether they differ.

| Week | D, µV | L, µV | C, µV | C with ±2 px | C with ±4 px | C with ±4 px, chart alone |
|---|---:|---:|---:|---:|---:|---:|
| 8 | 108.00 | 27.39 | +80.61 | 76.44 to 84.63 | 72.23 to 88.42 | 51.92 to 109.71 |
| 10, additional | 90.37 | 0.24 | +90.13 | 75.91 to 104.71 | 61.92 to 119.77 | 61.92 to 119.77 |
| 12 | 71.80 | 11.45 | +60.35 | 56.79 to 63.81 | 53.21 to 67.06 | 38.52 to 82.79 |

Endpoints are rounded to the nearest 0.01 µV. This precision lets someone check the arithmetic. The intervals cover specified reading errors. They omit sampling uncertainty, potential acquisition errors and confounding. A positive C does not demonstrate preservation in any specific eye or imply unchanged light-adapted function.

Use [printed dark means](../../mouse/means.csv) for weeks 8 and 12 with ±0.05 µV per printed mean in the sensitivity analysis. Other means come from all ten dots per group in each panel. Five complete bilateral pairs receive the same weights as ten eyes for a group mean, independent of their invisible pair labels. Mouse-level variability is a different matter. We retained the [original readings](../../errors/centres.csv) and an [alternative reading of dark dots](../next/shayan/marks.csv). The final column ignores the text anchors entirely.

For each panel, the group gap is the difference in mean pixel heights, Reg minus Vit in downward row coordinates, multiplied by the voltage span divided by the positive pixel span. A common offset cancels. Independently move each mark and both endpoint ticks up to the stated tolerance. Test both extremes of the numerator and denominator, sharing the calibration across groups in each panel. Take the smallest and largest results over the two readings. These direct limits do not use the plotted SEMs.

## How much would scale matter?

Replace C with D − λL for any positive λ. A tie requires L > 0 and λ = D/L. At week 8 the nominal tie is 3.94, at week 12 it is 6.27. For instance λ = 5 gives about −29.0 µV and +14.6 µV respectively. With the printed anchors and four pixels of latitude the tie can range from 3.03 to 5.49 at week 8 and 3.88 to 14.85 at week 12. At week 10 the estimated light gap spans zero even at two pixels, so there is no finite upper bound on the tie. These are exploratory display choices. None is a measured baseline ratio or an estimated gain.

A lab can resolve the scale question by retaining the original absolute amplitudes for each eye and visit, checking the b-wave reference and trace flags, and showing both raw and relative changes when baselines are reliable. A trough-to-peak amplitude can change because the trough moves. The chart alone cannot assign that change to the positive peak.

[Plan](Plan.md) · [Publisher figures](shayan/Figures.md) · [Supplement](shayan/README.md) · [Index cross-check](shayan/Links.md) · [Mouse omissions](Influence.md)

Run `python -B -S adaptation.py` here. The optional `python -B adaptation.py --image ORIGINAL.webp` checks the pinned source hash, all twelve endpoint tick centroids and dark-pixel support near each transcribed height using Pillow. Marker support alone cannot identify overlapping marks.
