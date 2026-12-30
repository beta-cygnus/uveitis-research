# How much can averaging hide?

**Keep the original side labels.** A mouse mean preserves the group waveform when the same eyes contribute equally. It can hide how differently those eyes would respond to different recording gains. In one five-mouse subset, allowing a separate gain per eye increased the sensitivity coefficient D by 0.05030 over a gain shared by both eyes of each mouse. If the total gain spread were 0.16, that difference would add 0.00805 to the largest possible gap between two amplitude ratios.

This is a calculation on single-session wild-type controls in the [Liber archive](https://doi.gin.g-node.org/10.12751/g-node.91g71z/). **One session cannot measure recording drift.** The same animals supply the [bilateral starting scales](../scales/README.md). This analysis cannot validate a disease mechanism, a technical limit, a new cohort or a comparison across visits.

## What D means

Take a positive a-wave magnitude a and the signed peak P = b − a from the same trace convention. Use the same weights for both endpoints. In five complete bilateral mice each eye contributes 1/10, whether we first average within mouse or pool the ten eyes. For each block j sharing one possible gain, sum that block’s shares of the group’s a and P totals to get xⱼ and yⱼ.

`D = ½ Σ |xⱼ − yⱼ|`

Under the [pure-gain assumptions](../handoff/README.md), the difference between the two later-to-start ratios is Σ (xⱼ − yⱼ) gⱼ. Its absolute value cannot exceed D times the gain spread. This bound can be reached at a single strength by assigning high and low gains according to the signs of the share differences. Combining blocks cannot increase D, by the triangle inequality. A fit at one strength need not work at another.

* **Eye** permits ten gain values. **Mouse** permits five, one per bilateral pair.
* **Side** permits one for all right eyes and another for all left eyes. This is a sensitivity scenario. The archive supplies no channel assignments for a second visit.
* **Common** permits one value for all ten, so D is zero. **Eye minus mouse** measures the difference within the very same subset.

## Every five-mouse subset within each panel

We selected 60 controls from four panels, excluding the six reused Mdx52 controls. At both dark-adapted levels all 120 signed eye peaks and 60 bilateral means were strictly positive. No absolute value, deletion or replacement was applied to P. There are 13,896 overlapping subsets at each strength. These counts are descriptive and do not estimate probabilities.

| Panel | Log level | Subsets | Mouse D median | Eye D median | Eye D maximum | Eye D > 0.1 | Eye D > 0.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| DMDnull | +0.3 | 792 | 0.05987 | 0.06765 | 0.11989 | 38 | 0 |
| DMDnull | −0.7 | 792 | 0.06707 | 0.07373 | 0.12320 | 51 | 0 |
| Mdx | +0.3 | 4,368 | 0.05055 | 0.05732 | 0.12695 | 86 | 0 |
| Mdx | −0.7 | 4,368 | 0.09463 | 0.09606 | 0.17386 | 1,909 | 0 |
| Mdx2cv | +0.3 | 4,368 | 0.08603 | 0.09410 | 0.18053 | 1,737 | 0 |
| Mdx2cv | −0.7 | 4,368 | 0.14122 | 0.14348 | 0.24168 | 3,897 | 191 |
| Mdx5cv | +0.3 | 4,368 | 0.05388 | 0.05613 | 0.10370 | 7 | 0 |
| Mdx5cv | −0.7 | 4,368 | 0.06291 | 0.07414 | 0.12701 | 352 | 0 |

[Full aggregate table](distances.csv) gives each minimum, median, maximum and counts strictly above 0.1, 0.2 and 0.3 from exact arithmetic. None exceeded 0.3. With one gain per side the maxima were 0.05747 and 0.06375. The [fictional example](../handoff/README.md) uses D = 0.25. At the same hypothetical gain spread of 0.16, the largest observed D here would permit a ratio difference of at most 0.03867. The fictional difference is 0.04. Do not transfer this limit to another study or interpret the ratio gap as a trough shift in µV.

## Reproduce

Run `python -B -S distances.py` in this directory. This checks the aggregate digest, signs as reported, ranges and counts. It recomputes all 27,792 mouse-level subset results from the existing bilateral table using half the absolute sum. The bilateral table cannot recover individual eye weights.

For the full replay, save the original ZIP from the [dataset page](https://doi.gin.g-node.org/10.12751/g-node.91g71z/) and run `python -B -S distances.py --archive PATH_TO_ZIP`. The [verified workbook reader](../scales/scales.py) checks the original digest, units, side labels and earlier normalized profiles. We join by mouse and side, compare the bilateral results, stop on any nonpositive signed peak, then compare the full aggregate file. The calculation checks positive sums against absolute sums after grouping. Add `--print-table` to emit the aggregate CSV. It emits no original identifiers or eye-level measurements.

**Credit.** Liber, Barboni, Aoki, Kremers and Vaillend, [Electroretinogram defects in mouse models of Duchenne muscular dystrophy](https://doi.org/10.12751/g-node.91g71z). Derived table and summaries under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include control selection, signed subtraction, grouping by side or animal, subset enumeration and summary calculations.
