# Exact check for the four fictional groups

Use the [reporting example](Decision.md) at one strength. In order, the cells are disease and comparison with exposure, then disease and comparison without exposure. Give each cell one independent inverse gain h between 1/G and G. Each can have its own net offset of magnitude at most U. The same h and offset act on both waves within a cell.

| Recorded interaction | Later peaks b − a in µV | Minimum U at G = 1.10 | Condition for U = 0 |
|---:|---|---:|---|
| 0 µV | 170, 190, 180, 200 | 0 | G ≥ 1 |
| −20 µV | 170, 190, 200, 200 | 17900/8219 ≈ 2.177881 µV | G² ≥ 3 |
| +20 µV | 170, 190, 160, 200 | 3950/1839 ≈ 2.147906 µV | G² ≥ 2 |

At the hypothetical limit U = 2.16 µV, only the positive interaction among the two nonzero examples could be erased. At G = 1.02, neither nonzero example fits even with unrestricted offsets. With one shared gain across all cells, neither can fit at any positive gain. These conclusions concern model compatibility at exact example values.

## Calculation

All starting pairs are identical, so their interaction is zero. All later a magnitudes are 100. With signs s = (+1, −1, −1, +1), equalizing both interaction contrasts requires

`Σ sᵢ hᵢ Pᵢ = 0` and `Σ sᵢ hᵢ (100 − uᵢ) = 0`.

The first equation is feasible exactly when the larger unsigned peak sum over the two sign classes is at most G² times the smaller. At fixed feasible h, the smallest U equals the absolute value of `100 Σ sᵢ hᵢ / Σ hᵢ`. The triangle inequality gives this lower bound. Multiplying the signed ratio by each sᵢ gives offsets that attain it. Their magnitudes cannot exceed 100, so both corrected amplitudes remain nonnegative.

The signed ratio has a positive denominator. Its extrema occur at vertices of the gain box cut by the first equation, where at least three gains lie at endpoints. If the extrema straddle zero, a zero offset works. Otherwise take the smaller absolute extreme.

For zero offset in the −20 example, the equations give h₂ = 3h₁. Setting h₃ = h₁ and h₄ = h₂ attains this limit. In the +20 example h₃ + h₄ = (h₁ + h₂)/2, attained with h₁ = h₂ = 2h₃ = 2h₄. These are direct checks of the last column.

Run `python -B -S interaction_check.py` for [24 exact cases](interaction_check.py). This is an arithmetic example with no independent exposure or disease data.
