# An independent count with every split kept intact

This checks one [stress scenario](../Stress.md). It uses the printed b-wave anchor, both chart readings with ±4 pixel displacement, peak change b−a, no net offset and the +0.3 log cd·s/m² dark-adapted [control scales](../scales/README.md). Gains may differ by group and date within [1/G, G]. The same two baseline groups apply to both dates. A common change may be nonzero and different at each date.

| Gain cap G | Week 8 | Week 12 | Both dates, same assignment |
|---:|---:|---:|---:|
| 1.10 | 0 | 6,182 | 0 |
| 1.15 | 1,457,384 | 5,358,971 | 1,457,384 |
| 1.20 | 5,855,526 | 6,070,680 | 5,855,526 |

Each column uses **6,070,680** ordered assignments. At G = 1.15 the Mdx control panel supplies **1,449,891** of the 1,457,384 two-date fits. Among the 4,052,664 assignments from the three other panels only 7,493 fit. The same mice recur across assignments. These counts depend on control panel size and amplitudes. They estimate neither a probability of recording drift nor a distribution of [Shayan](../shayan/README.md) eye baselines.

## Method

Write X and Y for the two assigned bilateral control means and (r,v) for a paired chart change. At gain one the V minus R contrast is positive. All final measured magnitudes are positive even using the lowest control value in place of either mean. The smallest attainable contrast for the pair is

`(Y+v)/G − Y − G(X+r) + X`.

By continuity, equality is possible iff this is nonpositive for some intact chart pair. With G > 1 the criterion is `Y + G X ≥ min(v − G²r)/(G−1)`. Week 8 has the higher cutoff at all three caps, hence every week-8 fit permits a week-12 fit on that assignment. This does not require identical gains or identical chart displacements across dates.

[check.py](check.py) imports only the [chart pairs](../contrast.py) from the contrast analysis. It enumerates all ten-mouse unions in each panel and all 252 ways to give five to R, leaving the complementary five to V. For a fixed union, X + Y is constant. The code sorts the 252 R sums without deduplicating and compares them to the two exact integer cutoffs. This gives 16,632 splits in DMDnull and 2,018,016 in each of three larger panels. Six previously reused Mdx52 controls are excluded.

For an existence check, DMDnull ranks 1–5 versus 6, 7, 8, 11, 12 give means 336.982 and 301.681 µV. Intersecting each group's possible change interval directly permits about −27.170 µV in both at week 8 with gains 0.869582 and 1.149976, and −28.780 µV at week 12 with gains 0.877650 and 1.137925. These are constructed values. The script verifies the unrounded equalities with fractions.

Run `python -B -S check.py` here to verify [counts.csv](counts.csv), the example, two toy panels by direct group-pair enumeration and an exact boundary tie. Optional `--limits PATH` targets another local limits directory. The derived counts use [Liber et al.](https://doi.org/10.12751/g-node.91g71z) control amplitudes and are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See the [source changes](../scales/README.md).
