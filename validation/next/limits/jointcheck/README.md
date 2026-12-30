# When separate gain checks pass and one common explanation fails

**On one fixed control example at week 12 and gain cap 1.15, each of a, b and the derived peak could separately lose its between-group contrast with no offset.** Requiring each group to use the same gain for both waves raises the minimum allowed net trough term to **40.58 µV** per group. This illustrates why a lab needs the *paired* absolute wave measurements before evaluating a recording explanation. The offset is a fitted requirement under assumed starting levels, not observed movement.

[Question](../JointPlan.md) · [Inputs and solved examples](examples.csv) · [Independent exact check](check_joint.py). Use the first [a chart reading](../../shayan/marks.csv) at its nominal coordinates, the [reported b mean changes](../../../../mouse/means.csv) and P = b − a. For each baseline scenario require the corrected mean change to agree between R and V, separately for each wave. Gains can differ by group and week within [1/G,G]. Group offsets have opposite signs at the minimum and may change between weeks. No fixed date-specific reference error is imposed.

| Starting means (P, b), µV | Week | G = 1.10 | G = 1.15 | G = 1.20 |
|---|---:|---:|---:|---:|
| DMDnull control split | 8 | No fit | No fit | 40.27 |
| DMDnull control split | 12 | No fit | 40.58 | 40.54 |
| Both (950, 1414) | 8 | 12.04 | 12.04 | 12.04 |
| Both (950, 1414) | 12 | 18.85 | 18.85 | 18.85 |
| Both (144, 276) | 8 or 12 | No fit | No fit | No fit |

Numbers give the minimum net bound U in µV. No fit means P already rules out matching corrected mean changes, even with unlimited shared trough shifts. The [DMDnull split](../alloccheck/README.md) assigns ranks 1–5 to R and 6, 7, 8, 11, 12 to V at +0.3 log cd·s/m². Taking both P and b from those same [bilateral records](../scales/README.md) gives R (336.982, 700.154) and V (301.681, 630.175). The earlier allocation check allows chart disagreement and ±4 pixels. This nominal check does neither. All three starting scenarios are hypothetical for Shayan. The equal-group pairs are round-number sensitivity inputs near the [external B6 illustration](../comparable/README.md) and [related chronic study](../repeat/README.md). They do not reproduce any exact group estimate.

## Independent calculation

Let P and B denote the group baselines and P′ and B′ their values after adding the published or chart changes. Write h = 1/g, x = hR/(hR+hV) and z = 1/(hR+hV). The gain rectangle becomes four bounds, with both x and 1−x between z/G and Gz. Peak equality imposes a line. The second comparison minimizes an absolute linear expression on that line.

```
(1−x)P′V − xP′R = z(PV−PR)
U = |(1−x)B′V − xB′R − z(BV−BR)|
```

Thus only the two segment ends and a possible zero are needed. The code reconstructs the original equalities and verifies positive corrected magnitudes. For identical starting means, P equality fixes the reciprocal gain ratio and U becomes |P′R B′V − P′V B′R|/(P′R+P′V) at every feasible cap.

Run `python -B -S check_joint.py` here for 18 exact nominal problems and boundary checks. The three `_alone` columns permit separate gains and zero offset for each endpoint. Printed decimals are rounded witnesses. No individual-eye linkage or sampling inference follows. The control-derived results use [Liber et al.](https://doi.org/10.12751/g-node.91g71z) and are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
