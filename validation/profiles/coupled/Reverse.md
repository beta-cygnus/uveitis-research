# What extra constraint can two waves test?

**Two strengths can expose a conflict in the common gain. At least three are needed to expose a conflict in input shift alone.** This is a limit of the [positive nondecreasing model](README.md) with unconstrained wave-specific gains. It concerns interpretation of an existing archive. No inference about tissue damage follows.

## Why two strengths never give `no_shared_q`

For one wave let x₁ ≤ x₂ and y₁ ≤ y₂ be positive peaks at strengths s₁ < s₂ in the earlier and later recording. If errors are allowed, take any ordered values in their measurement intervals. This is possible after the within-visit checks pass.

* With q > 1 choose g = y₁/x₂. Then y₁/g equals x₂. These two peaks can occur in either input order, or tie. Both lie between x₁ and y₂/g.
* With q < 1 choose g = y₂/x₁. Now y₂/g equals x₁, between y₁/g and x₂.

Each construction works for every q on its side of one. Use the same q for both waves and choose their gains separately. If q is fixed at one, individual feasibility already implies shared input. Thus two strengths cannot rule out a shared q alone. Strictly increasing curves, additional shape rules or restrictions on the gains change the argument.

Three strengths suffice. Take (1, 4, 16), q in [0.5, 2] and exact fictional readings. Wave A goes from (1, 2, 3) to (1, 2, 9). For q ≤ 1 the strongest pair requires g ≥ 3, while the middle later peak at effective strength 4q requires g ≤ 2 from the first earlier peak. For q > 1, g = 1 fits. Wave B reverses these visits and needs q < 1. This is a genuine input conflict under the model.

## A sharp common-gain boundary

At strengths (1, 4) and q in [0.5, 2], take fictional A (40, 80) → (72, 144) and B (80, 160) → (50, 100). Each wave permits g = 1 alone. At q = 1 separate gains 1.8 and 0.625 suffice. Intersecting the two waves' **separately projected** gain sets gives [0.9, 1.25], but **no single pair of q and g** fits exactly.

Write h = (1+e)/(1−e) for tolerance e per reading. At q > 1 the tight cross-wave constraints are 0.9/h ≤ g ≤ 0.625h. At q < 1 they are 1.8/h ≤ g ≤ 1.25h. At equality q = 1 both sets apply. A common gain first becomes possible at h = 1.2, or **e = 1/11**. Exactly two gains, 0.75 and 1.5, then work. They imply opposite directions. Scale one first fits at e = 3/13. Duplicate waves, by contrast, give precisely the original single-wave constraints.

## Independent replay

Run `python -B -S reverse.py` here. For an assumed g and an earlier peak xᵢ and later yⱼ, the check requires q > sᵢ/sⱼ if g < yⱼ/(xᵢh), or q < sᵢ/sⱼ if g > h yⱼ/xᵢ. Otherwise that pair imposes no ordering. Intersect these open constraints with the closed q range. Only a finite set of g cutoffs can change them. Test each cutoff and each intervening region, including the outer regions. Endpoint equality relaxes strict constraints. For individual gains, intersect the resulting feasible q sets across waves. For a common gain, join the constraints before projection. This reverses the main solver's search order.

The script compares all six decision categories and exact gain sets on 87 deterministic cases, checks 15 invalid inputs and exercises 216 two-strength constructions. Add `--rabbit` to compare the ten primary five-strength profiles under the [fixed plan](PLAN.md). This repeats a calculation on the same data, with the [original timing, identity and trace limitations](../../../repeat/Audit.md).
