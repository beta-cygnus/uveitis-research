# Week 10 with two pixels of latitude

**Removing one possible bilateral mouse in each group still leaves at least +1.516 µV.** The earlier [short argument](README.md) proved +0.398 µV. A feasible assignment now comes within 0.000001 µV of the sharper bound. At three pixels a negative result is possible. None of these limits describes sampling uncertainty.

This addresses [Shayan et al., Figure 4B](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/#F4). For each panel take Vit minus Reg mean b-wave change, then subtract the light contrast from the dark. Assume a two-pixel allowance on every marker, endpoint tick and cap. Use a common calibration for the two groups in each panel, independent between panels. Crucially, require a symmetric SEM from the original five bilateral mouse means. The dark readings agree at week 10. Without confirmed assumptions, use this as a sensitivity result only.

## Proof

Work in downward pixel rows. Let μ and S be the original mean and SEM, d the omitted mouse’s mean, z the four remaining mouse means and m their average. Splitting the sum of squared deviations gives

```
μ = (4m + d)/5
S² = (m − μ)² + Σ(z − m)²/20.
```

**Dark Reg.** Minimize m. The [cap readings](../../../errors/centres.csv) imply S ≤ 11, μ + S ≤ 1195 and μ − S ≥ 1173. Thus d ≤ μ + 4S ≤ 1228. Omitting the two largest dots would require d ≥ 1229. Only omitting rows 1194 and 1243 can now give m below 1173.875, and then m ≥ 1173.125 and d ≤ 1220.5.

For those eight remaining dots, across all 105 bilateral partitions, the largest z is at least 1185.5. The largest two sum to at least 2356.5. At fixed m in this interval the smallest allowed squared spread therefore occurs at

```
1185.5, 1171, 2m − 1178.25, 2m − 1178.25.
```

In descending order these have the lowest possible first and first-two sums. Equalizing the last two also minimizes the first-three sum at fixed total. Increasing any of these partial sums while keeping the others at least as large cannot lower the sum of squares, by convexity. The resulting lower bound on Σ(z − m)²/20 must satisfy

```
[(m − 1185.5)² + (m − 1171)² + 2(m − 1178.25)²]/20
≤ (μ − 1173)² − (m − μ)²
≤ (m − 1173)(0.6m + 488.2 − 1173).
```

Here 488.2 is twice the upper bound on d divided by five. The first expression decreases and the last increases. Their intersection gives the lower limit on m, about 1173.50552.

**Dark Vit.** Maximize m. Only omitting rows 1071 and 1083 can give m above 1161.5. Every pairing of the remainder has at least one mean ≤1151. Equalizing the other three at fixed sum gives a lower bound on their joint spread. The two caps imply S + |μ − 1146.5| ≤ 18. The triangle inequality on the vector with components m − μ and the four centered residuals divided by √20 then gives

```
(m − 1151)²/15 ≤ Σ(z − m)²/20 ≤ 18² − (m − 1146.5)².
```

The upper limit on m is about 1164.17560. The left side increases and the right side decreases over the relevant range.

**Combine the panels.** The light Reg minus Vit pixel gap is at most 25.25 by removing its most favorable pairs and moving the retained marks. Let r and v be the dark limits just derived. Use the widest dark span and narrowest light span in pixels to obtain

```
(r − v) × 600/252.3 − 25.25 × 200/244.3.
```

Run `python -B -S sharp.py` here. The [checker](sharp.py) brackets both roots with exact fractions. It constructs one assignment on the feasible sides of the two roots, matching the original caps and moving each pair of markers by its own common shift. It verifies the original 40 marks, endpoint choices and predicted zero, then recomputes the retained contrast. The minimum lies between 1.51637753 and 1.51637754 µV. The extra decimals verify the optimization, without claiming that precision for the measurements. No mouse or eye label was recovered.
