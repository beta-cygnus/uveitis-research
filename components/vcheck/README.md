# Which visit would have to hide a structural grade?

**Most new examples require a larger miss at the later visit.** Of nine additional mouse-weeks that can have a falling six-component total and rising structural grade under the one-point stress, eight require *more* missed structural grades at the end of the interval. The exception is M4, weeks 9 to 10. Adding one missed point at week 9 changes a tie in the total to a fall and leaves a one-point structural rise.

This post hoc check uses the [same six mice](../README.md) and [rules](../Visibility-plan.md). Count 66 successive bilateral intervals, with both changes at least one point. S denotes fundus structure and V denotes vitreous grade. Each hypothetical miss adds one to S and to the total in one eye at one visit, allowed only for V ≥2 in that eye. No error rates, true tissue trajectories or side identities are estimated.

| Allowance with no budget limit | Total declines D | Also S rises N | Largest N/D | Fewest edits for largest N | Fewest edits for largest N/D |
|---|---:|---:|---:|---:|---:|
| Eligible misses anywhere | 8–20 | 0–10 | 10/12 | 10 | 12 |
| Every offset change follows that eye's V change | 11–18 | 0–9 | 9/13 | 8 | 8 |
| As above, also forbid opposing V movements between eyes | 12–16 | 0–2 | 2/13 | 1 | 1 |

The last row is an extra assumption. If the bilateral V sum falls, neither eye's V can increase. If the sum stays flat, both eyes stay flat. S movements remain unrestricted within the recorded scale. In all three rows an earlier miss at M6 week 5 can remove the one recorded event while making the fall in total larger. These are possible histories, without probabilities.

## An arithmetic cross-check

Let F be the original total fall, G the original S rise, and h the number of misses at the start minus the number at the end. Corrected fall and rise are **F + h** and **G − h**. Their sum is always the fall of the other five components. To reach threshold k on both, h must lie between k − F and G − k. Its possible values also depend on V at each visit. A summed V permits at most min(2, floor(V/2)) misses.

At k = 1 the following ten intervals, specified by mouse and starting week, are the only locally feasible events. None share an endpoint. At k = 2 none qualify.

| Required earlier minus later misses | Starting weeks |
|---|---|
| −2 | M2 week 6 |
| −1 | M1 week 6, M2 week 9, M3 weeks 6 and 9, M4 weeks 3 and 11, M5 week 3 |
| 0 | M6 week 5 |
| +1 | M4 week 9 |

All ten have a falling V sum. Under the direction rule an extra later miss needs an eye whose V rose while the other eye's V fell. Two extra misses would require both eyes to rise. This eliminates M2 week 6. Prohibiting opposing movements eliminates all negative h in the table. That restriction also preserves every original total fall, since all 12 accompanied a V fall. Adding M4 week 9 requires a thirteenth decline.

**Why the joint fraction cannot be higher.** At baseline eligibility, M1 week 4 and M6 week 9 always contribute declines without an S rise. Thus D ≥ N + 2. Under the direction rule M2 week 6 contributes a third such decline, and at least one of M3 weeks 5, 6 and 9 must contribute a fourth.

For M3, weeks 6 and 9 each start a two-point total fall. Neither fall can vanish under the direction rule since that would require two extra later misses. To keep both joint and remove the one-point fall at week 5 would require offsets of 0, 1 and 2 over weeks 5–7. At week 7 the V sum of 4 then splits 2 + 2. Week 8 has V sum 6, so neither eye can fall below 2 and both offsets must remain. Week 9 has sum 7, so at least one offset must remain. The subsequent V fall from 7 to 4 only permits a V increase on one side via 3 → 4 while the other goes 4 → 0. That allows at most one offset at week 10. It cannot supply the required extra later offset. Hence D ≥ N + 4. Enumeration attains all three fraction ceilings above.

## Independent replay

Run `python -B check.py` from this folder with Python 3.10+. The script reads only `projection.csv`, `visibility.csv`, `earlier.csv` and `single.csv` from the parent folder, or specify that directory with `--base`. It imports no original analysis code and writes nothing.

The check enumerates every admissible sequence of 12 bilateral offsets before reducing to counts. Each prefix retains all possible first-eye V grades and offset flags. An allowed switch bounds the first-eye change as an integer interval, since the second-eye change is the bilateral change minus the first. The original S split does not constrain an offset here because the recorded maximum is 3 and the hypothetical maximum is 4. The fixed terminal S totals admit the six recorded grade-3 eyes. Each completed sequence directly recomputes both corrected scores and tracks declines, joint events and retained original joint events. Combining the six mice preserves attainable denominators. The script also rechecks all seven earlier-only explanations, 64 single-edit rows and all 112 budget rows for the base and linked models.
