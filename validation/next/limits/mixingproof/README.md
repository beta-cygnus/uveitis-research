# How differently would the two signals have to weight the eyes?

**The week-12 minimum is about 0.46542 total variation at G = 1.15.** This is a sharp threshold for a constructed explanation using six-decimal [worksheet means](../ui.js). The [Shayan split](../Joint.md) uses hypothetical starting amplitudes. The [Ou readings](../clinic/README.md) come from a separate diabetic retina study. Each row tests one pair of visits, with zero additive shift, central readings and no constraint on individual biological changes.

| Comparison | G | Least possible maximum total variation, or incompatible change intervals |
|---|---:|---|
| Shayan example, week 8 | 1.15 | Peak gap 7.83446 µV |
| Shayan example, week 12 | 1.15 | 0.465420 |
| Shayan example, week 8 | 1.20 | 0.332856 |
| Shayan example, week 12 | 1.20 | 0.342438 |
| Ou, day 0 to 180 | 1.20 | a gap 2.62260 µV |
| Ou, day 45 to 180 | 1.20 | a gap 35.45017 µV and peak gap 49.98452 µV |

A gap rules out equality under these assumptions even with disjoint contributions. Total variation describes signal shares. It cannot be read as the percentage of affected eyes or the probability of a recording error.

## Sharp bound from group means

Use a-wave magnitude and peak P = b − a. Within a group write final means A and P, starting means A₀ and P₀. Assume nonnegative final signals with positive totals. With common weights wᵢ, let αᵢ = wᵢaᵢ/A and πᵢ = wᵢPᵢ/P. Their total variation is half the sum of |αᵢ−πᵢ|. Let D bound both groups' total variations.

Each eye's reciprocal gain hᵢ lies in [L,H] = [1/G,G] and acts on both signals. The weighted reciprocal gains s = Σαᵢhᵢ and t = Σπᵢhᵢ satisfy |s−t| ≤ (H−L)D. Indeed, the positive and negative parts of α−π each have mass equal to the total variation.

This condition is sufficient when only means are fixed and each group has at least two positive-weight eyes. Put one block of eyes at H and the other at L. Give the H block shares (s−L)/(H−L) and (t−L)/(H−L) of the two signals. Divide each block's signal total by its weight to obtain individual amplitudes. The resulting variation is exactly |s−t|/(H−L). When G = 1 the two unadjusted changes must agree across groups, and identical shares suffice.

## Exact calculation

Let x and y be the common corrected changes in a and P. Equality in those two quantities also gives equality in b. Intersect each group's intervals [LA−A₀, HA−A₀] for x and [LP−P₀, HP−P₀] for y. For d = (H−L)D each group also requires

```
|x − (A/P)(y + P₀) + A₀| ≤ A d.
```

At fixed y every lower endpoint for x must be below or equal to every upper endpoint. Comparing all pairs gives linear lower bounds on d as a function of y. Their individual minima on the allowed y interval and the crossing heights of descending with ascending lines supply the sharp joint lower bound. At that height every lower limit on y is at most every upper limit. The [exact script](mix.py) constructs x and y and checks both groups by rebuilding their two-eye means.

**Boundary zeros matter.** In each feasible Shayan example, the lower limit on x from R and upper limit from V give

```
d ≥ [A_R(y+P0_R)/P_R − A0_R − A_V(y+P0_V)/P_V + A0_V] / (A_R+A_V).
```

The right side increases strictly with y and attains the computed minimum only at t in V equal to L. The other three weighted gains are interior. Some eye in V must then have positive a and zero P. With strictly positive signals in every eye the tabulated value is an infimum. Increasing y slightly while holding x fixed gives strictly positive constructions arbitrarily close to it. Negative individual peaks invalidate the probability-share argument.

## Why an observed roster can fail

Take two equally weighted eyes per group, G = 1.25, starting (A,P) of (100,100) and (109,100) µV and final means (100,100) in both. In R the first eye supplies 40% of a and 50% of P. In V it supplies 60% and 50%. The remaining shares belong to the second eye. Both groups have variation 0.10. Reciprocal gains (1.25,0.80) in both groups give common changes (−2,+2.5) µV.

Now change only the first eye's shares in V to 80% and 70%. The group means and both variations are unchanged. The required 9 µV difference equals the maximum 100 × 0.45 × (0.10 + 0.10). Both pairs of gains are therefore forced to the same extremes as before. The corrected peaks are 102.5 and 111.5 µV, so equality fails. Retain the eye-level readings and weights to test an actual roster.

Run `python -B -S mix.py` here for exact fractions, the boundary checks and both synthetic rosters.
