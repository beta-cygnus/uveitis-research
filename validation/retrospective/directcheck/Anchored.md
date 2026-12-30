# How much do the printed dark means constrain an omission?

**The lowest remaining dark-minus-light contrast at four pixels rises from +1.60 to +12.40 µV at week 12** when we require the original ten eyes to agree with the paper’s two dark-adapted mean changes. These are lower bounds for removing one bilateral contribution from one group. The other group keeps all five mice.

[Shayan et al., Figure 4B and ERG results](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/#F4) report changes from week 0. For each adaptation state subtract the Reg mean change from the Vit mean change. Subtract the light contrast from the dark contrast. Each column below gives a lower bound in µV rounded down.

| Week | Radius per dot and tick | Remove one Reg mouse | Remove one Vit mouse |
|---|---:|---:|---:|
| 8 | 2 px | +38.22 | +27.57 |
| 8 | 4 px | +31.82 | +21.06 |
| 12 | 2 px | +17.64 | +30.01 |
| 12 | 4 px | +12.40 | +24.78 |

Only weeks 8 and 12 have [printed dark means](../../../mouse/means.csv). The [chart-only check](../Influence.md) also covers week 10. There was no reported omission. The calculation retains the original [assignment limitation](../Assignment.md), assumes complete bilateral records and gives the two eyes of every mouse equal weight. Removing one mouse **from each group** is a different question and [can reverse the ordering](README.md).

## Calculation and audit

Allow each printed full-group dark mean ±0.05 µV, including both endpoints. For each dark panel let the voltage at pixel row y be x − k y, with k positive. One common calibration applies to both groups. A tick with value h and row t gives the following interval for x at a radius e pixels.

```
h + k(t − e) ≤ x ≤ h + k(t + e)
```

A printed mean p and original mean row m give the same inequalities with h = p, t = m and another 0.05 µV on either side. Intersect both ticks and both means. For each possible omitted pair, sign the dark values negative for Reg and positive for Vit. Let R and O be the signed retained and omitted means at nominal dot positions for this calibration. Let F be the lower end of the signed printed interval. The smallest signed retained contribution is

```
max(R − k e, (5 F − (O + k e)) / 4).
```

The first term uses the remaining eight markers. The second follows because four retained mice and one omitted mouse must reproduce the original mean. For the intact group use max(R − k e, F). Their sum is linear on each side of the two lines where a maximum switches terms. Its minimum occurs at a vertex of the resulting polygons. The checker intersects every pair of boundary and switching lines. It reconstructs feasible shifts for all ten dark markers in both groups at each optimum and checks the complete means.

The light panel has no printed restriction. Move retained marks in the direction that increases the light contrast and take the more adverse endpoint span. Since any chosen dark pair can correspond to any light pair without eye identifiers, each of the 45 candidate omissions can be checked independently in each panel. Remaining dots can always be paired. Both available dark readings are tested separately.

These limits apply to the stated coordinate intervals. They permit independent movement of markers and ticks, even a mark beyond an outer tick. They omit SEM and extra shape constraints, so imposing those could raise the lower bounds. Neither the reading tolerances nor the omissions describe sampling uncertainty. No actual mouse was identified.

Run `python -B -S anchored.py` here. [Code](anchored.py) · [Inputs and axes](omit.py) · [First readings](../../../errors/centres.csv) · [Second dark readings](../../next/shayan/marks.csv)
