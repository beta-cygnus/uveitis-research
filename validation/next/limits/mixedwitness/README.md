# What if two eyes in the same group have different gains?

**The +0.3 exclusion depends on a common gain within each group.** Two explicit examples match the [group calculation](../Population.md) at both dates with less than 20 µV of net shift per eye. They change one key assumption by letting different mice in a group have different gains. Each mouse keeps the same gain at both follow-ups. All simulated a magnitudes and peaks above baseline are strictly positive.

| Starting panel | G | Chart displacement | Variation in each group | Constructed shift at week 8, µV | At week 12, µV |
|---|---:|---:|---:|---:|---:|
| DMDnull | 1.20 | Nominal | 0.180 | 18.879 | 19.053 |
| DMDnull | 1.20 | 3.8 pixels | 0.119 | 19.071 | 19.466 |
| Mdx | 1.15 | Nominal | 0.180 | 16.307 | 18.591 |
| Mdx | 1.15 | 3.8 pixels | 0.126 | 14.787 | 17.286 |

These shifts work in the displayed constructions. Other choices could require less. Variation is half the sum of absolute differences between normalized final contributions to a and to P = b−a, using the same weights for both. The shifted examples move each a dot in the first reading down in R and up in V, with fixed ticks. All examples retain the printed b changes. These constructions reproduce group means only. They impose no individual dot or error-bar restrictions.

A [stronger, separate check](Dots.md) also enforces the plotted eye dots and SEM caps at both dates. That construction allows gains to vary by visit and needs the specified chart allowance.

## Reproduction

Run `python -B -S witness.py` here. The [exact check](witness.py) uses five [bilateral starting means](../scales/README.md) per group, assigning the same starting values to the two synthetic eyes of each mouse.

* DMDnull uses R ranks 1–5 and V ranks 6, 7, 8, 11, 12.
* Mdx uses R ranks 3, 5, 6, 7, 15 and V ranks 2, 10, 11, 12, 14.

Give the first four mice of R and the first mouse of V reciprocal gain H = G−0.001. The others get L = 1/G+0.001. Actual gains range from 0.83403 to 1.19856 in DMDnull and 0.87032 to 1.14868 in Mdx. The H block supplies 5% of V's final peak in DMDnull and 2.5% in Mdx. Solve for the share of R's peak that gives equal corrected peak changes. Decrease R's share and increase V's by the displayed variation to get their respective a shares. Within each block distribute each signal equally.

The same signed shift is applied to both waves within each group. Use +u in R and −u in V, subtracting the shift before multiplying by reciprocal gain. The unshifted difference in corrected a changes divided by H+L gives u. Matching a and P changes also matches b changes. The script checks every eye, both changes and every bound using exact fractions.

The follow-ups are hypothetical. The control recordings give starting scales only. They do not identify the original study's eyes, gain drift, calibration or treatment response. Derived control summaries adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) through averaging, reallocation and sensitivity calculations.
