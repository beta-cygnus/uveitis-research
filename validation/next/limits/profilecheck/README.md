# Can separate eye gains change the group conclusion?

**Yes, even with unchanged eye weights.** In the [first fictional strength](../handoff/README.md), each of the four eyes can be reconciled with zero shift and a gain ceiling of 1.10. This still works if each of the four one-eye animals gets its own gain. Sharing a gain across each entire group makes the fit impossible. Now treat each group's two eyes as fellow eyes in one animal. The group means are unchanged, but sharing gain within animal now fails too. This identifies a recording assumption worth checking. It provides no estimate of actual drift.

## What was tested

Run `python -B -S oracle.py` with the standard library to reproduce [54 fictional profiles](cases.json) and 216 exact decisions. Add `--print-json` to print the regenerated cases. Each object has a name, a list of rows in the order group, animal, side, a₀, b₀, a₁, b₁, the limits G and U, and four expected Boolean decisions. A true result means the two corrected group changes could agree for **both** waves. Modes share an inverse gain within one eye, one animal, one group or all eyes. Offsets remain eye-specific in every mode.

The cases include unequal numbers of eyes per animal, side and order changes, arm swaps, both strengths separately, positive, negative and zero b − a, and examples either side of an exact boundary. Equal animal weights matter. In one case a bilateral animal changes by zero and a unilateral animal by 20. Their group change is 10, while pooling eyes yields 20/3.

For a wider comparison run `python -B -S compare.py` with Node available. The [check](compare.py) adds 160 seeded synthetic tables and compares the browser's four status labels with independent calculations on all 214 tables, including group counts, means and the distance between later signal shares. That is 856 model decisions. This includes the 216 above.

## Independent geometric calculation

Give each animal equal weight within its group and divide that weight over its included eyes. Use a negative sign for R and positive for V. The target is the weighted difference of the two starting vectors. Each corrected later vector is h(a₁ − u, b₁ − u), where 1/G ≤ h ≤ G. Nonnegativity gives **−U ≤ u ≤ min(U, a₁, b₁)**. Clipping after averaging could accept an inadmissible correction.

Within each gain block enumerate both h endpoints and every combination of the eye offset endpoints. Their convex hull is exact. At a fixed h all intermediate offsets interpolate their endpoints. At fixed offsets every intermediate h interpolates its endpoints. Conversely, the substitution zᵢ = h uᵢ makes every bound linear in (h, zᵢ), so convex combinations are feasible. Add the blocks by summing pairs of vertices and taking the hull again. The test accepts exactly when the target lies inside or on the resulting polygon, line segment or point. All calculations use rational numbers.

This enumeration grows exponentially with block size. It is a small check on a computational method. It does not establish linkage or individual stability. The **crossed** cases swap complete follow-up profiles among equally weighted one-eye animals within a group. Every group decision survives. The eye-level check across two strengths can nevertheless change, as the [paired example](../handoff/README.md) shows. Multiple analyses of one archive do not supply independent validation.
