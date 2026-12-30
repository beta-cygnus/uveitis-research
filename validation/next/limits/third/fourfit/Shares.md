# How unequal must the measured contributions be?

**Any fit in the remaining Mdx split needs a week-8 signal-share distance above 0.2044 in V.** The [earlier 0.181 limit](../../mixing/README.md) therefore excludes it. The [positive example](Positive.md) reaches 0.256366. The minimum distance is unknown.

This result requires the [four-pixel assumptions](../../fouredge/README.md), including one gain per mouse across both follow-ups, G ≤ 1.15, a net trough allowance ≤ 20 µV, five bilateral means per group and nonnegative measured week-8 peaks. The two readings are alternative readings of the same chart. The [split screen](../../fouredge/proof.py) leaves one candidate under reading 1 and none under reading 2. Here a and P = b−a are measured before any correction, with nonnegative eye values and positive group sums. The conclusion also holds when computing distance between the five bilateral contributions.

The 0.181 limit comes from hypothetical starting controls. There is no evidence here that their distances carry over to follow-up. An archive with paired eye measurements can compute this distance directly. A value above 0.2044 would only clear this necessary check.

## Calculation

Keep the split with R ranks 1, 5, 6, 14, 15 and V ranks 7, 9, 10, 11, 12. Rank 9 refers only to an unrelated control used in the hypothetical assignment. Use X and Y from the [screen](../../fouredge/README.md), respectively the week-12 a residual after allowing the maximum net shift and the week-8 V minus R corrected peak contrast. A fit implies X + 2Y ≤ 0 at some gain vector. For any fixed measurements this expression is affine in the ten reciprocal gains. At least one of the 1,024 endpoint vectors must then satisfy the same inequality with those measurements.

* Only one vector survives the chart lower bounds. The high reciprocal gains H are on R ranks 5, 6, 14, 15 and V rank 9. All others are L = 1/H. This is a necessary test at a corner. It does not require the fitted gains themselves to be at that corner.
* At that vector, changing only V rank 9 from H to L in Y lowers Y by (H−L)P₉/5, where P₉ is its bilateral mean measured week-8 peak. If x is a lower bound on X at the original vector and y is a lower bound on Y after the change, then P₉ ≤ 5(−x/2−y)/(H−L). [The calculation](shares.py) gives an upper bound below 67.780 µV.
* Across the V dots and endpoint ticks, the mean a magnitude Ā is below 310.929 µV. The printed b mean with its rounding allowance gives B̄ above 641.968 µV. Even the two lowest b changes on the chart give B₉ above 449.272 µV after adding the rank-9 starting b. These deliberately favorable limits may come from different coordinate choices.

Total variation D bounds the difference in normalized shares over any subset of eyes. For the two eyes of V rank 9,

```
D ≥ (B₉−P₉)/(5Ā) − P₉/[5(B̄−Ā)] > 0.2044.
```

Run `python -B -S shares.py` here. The script uses rational arithmetic and the [chart bounds](../../fouredge/curve.py) to check the final split. Run `python -B -S ../../fouredge/proof.py` separately for the full Mdx screen. Control summaries adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) through averaging and hypothetical assignment.
