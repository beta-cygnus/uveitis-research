# Where the 50 µV result breaks

In [Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312), week 12 Reg-2.3, the data support a narrow statement. **With a two-pixel reading allowance, at least one fundus-positive eye with total retinal thickness within 5 µm of baseline had a dark-adapted b-wave more than 50 µV below baseline**, conditional on ten common eyes, distinct eyes for distinct marks and the published grade scale. The plotted grades alone raise that lower bound to two. At three pixels the 50 µV guarantee disappears. A smaller deficit remains forced.

| Total allowance per marker and calibration anchor | Certain thickness locations | Guaranteed count above 50 µV, plot / text | Lower bound on largest deficit in qualifying set, plot / text |
|---|---:|---:|---:|
| 2 px | 5 | 2 / 1 | 92.67 / 51.48 µV |
| 2.5 px | 5 | 1 / 0 | 90.72 / 49.70 µV |
| 3 px | 4 | 0 / 0 | 47.93 / 10.21 µV |
| 4 px | 4 | 0 / 0 | 44.44 / 7.01 µV |

Entries use the conservative archive calibration and round lower limits down. The 2.5 px stress explores another half pixel of uncertainty. Both alternative calibrations retain the 50 µV result at 2.5 but lose it at 3. These post hoc tolerances model raster reading error only. They say nothing about biological repeatability, retinal damage, mechanisms or the usefulness of any particular threshold.

## Attempted falsification

* [Figure 3B](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/figure/F3/) gives eight visible thickness locations. Both reads place the critical marker at y = 817. It can move beyond +5 µm at three pixels. The two unlocated slots add nothing to the lower limit. Perfect overlap and exact bar reconstruction are additional hypotheses. No missing positions are filled.
* [Figure 4B](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/figure/F4/) reports change from week 0. A point below the zero line has a **positive deficit** in µV. In the second read, move the y = 1519 center up 3 px and the other nine down 3 px. Move the +100 µV tick from 1420.230 to 1423.230 and use 120.07 / 194.1 pixels per µV. All five ticks remain within 3 px. The mean deficit still equals the printed 94.1 µV. The fourth-smallest becomes 49.968 µV. Six exceed 50. Four certain thickness locations can then be disjoint from those six. This challenges the marker-count argument only. It makes no claim to recover every bar, hidden point or mouse pairing.
* [Figure 2B](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/figure/F2/) gives ten positive grades. That condition adds no restriction to the plotted thickness–ERG overlap. A written mean of 3.5 on 0–4, allowing 0.05 rounding, needs at least nine positives with equally weighted eyes. The two readings disagree. One lost common-eye link can erase the one-eye text guarantee. Adding a separate OCT grade requirement with only eight certain positives also erases the >50 µV guarantee under either reading. Extra outcomes are correlated checks on the same group.

## Replay

Run `python -B check.py --base ..` here to compare all 360 week-12 Reg rows from [the main analysis](../thickness/snapshots.csv). Without `--base` the standard-library replay checks [the stress table](stress.csv) and the explicit counterexample by themselves. The script enumerates all subsets of certain thickness locations among electrical ranks after allowing for fundus exceptions. It takes separate minima for each claim. It never assigns measurements across outcomes.

Coordinates are zero-based in each native raster. The archive mode allows independent uncertainty in electrical zero and scale. The second uses an independent disk search and tick centroids with the same conservative scale allowance. The affine mode varies a common line through the two electrical axis endpoints. The latter two use the [second thickness calibration](../thickqa/scale.csv). For optional raw verification add `--figures DIRECTORY` with original [fig2.webp](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/67654cca2e86/nihms-2223742-f0002.webp) and [fig4.webp](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp), NumPy and Pillow. Disk radii 4 and 4.55 px differ by one pixel at two electrical locations. Both recover y = 1519 and identical fundus rows. Thickness reading is checked separately in [thickqa](../thickqa/README.md).
