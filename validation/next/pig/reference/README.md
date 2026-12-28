# Does the a-wave reference affect the two-wave result?

**One of the two failures depends on the chosen reference.** This [post hoc sensitivity](Plan.md) leaves every b-wave value, step, eye and visit unchanged. It challenges the [joint model](../Extension.md) on the same eleven right-eye DA profiles, steps 3–6. The first visible sample is a geometric alternative, with no evidence that it is a physiologically valid reference. The original measurements remain the primary analysis.

| a magnitude convention | B426 minimum error, shared gain | B435 minimum error, shared gain | Shared gain feasible at 10% |
|---|---:|---:|---:|
| Printed | 13.081% | 12.707% | 9/11 |
| Displayed N to a | 13.082% | 12.715% | 9/11 |
| First visible vertex to a | 7.859% | 12.556% | 10/11 |
| Printed value plus N offset | 7.883% | 12.548% | 10/11 |

The fixed unit gain fits 5/11 and separate gains fit 11/11 at 10% throughout. No other eye changes its shared-gain classification. B435 had a [timing flag](../audit/README.md) in step 1, outside the selected steps. That observation alone says nothing decisive about the four included steps.

**Why B426 changes.** Its baseline step 6 N marker lies four display quanta below the first vertex, with a further 17 quanta to the a marker. At 250 µV per division, each quantum is about 3.07 µV. Measuring from the first vertex gives about 64.42 µV instead of the printed 52.43 µV. Later step 5 has N at the same height as the first vertex. The [shared-gain contradiction](../Proof.md) depends on these two amplitudes. Changing the reference at every step admits an explicit fit for B426 with a twofold effective input ratio and a gain of 1.3 at 10% under both first-vertex variants. Recomputing the distances at display precision alone retains the original failure.

**Archive decision.** Keep the actual reference convention, marked trace and timing with the table. This sensitivity gives no basis for changing any trace or choosing the convention that produces the better fit. It cannot reveal illumination, gain or retinal physiology. The b-wave marker still depends on a, and the four variants are repeated calculations on the same eyes.

## Check

Run `python -B -S reference.py` here. The script uses [marker offsets](../audit/markers.csv), [division values](../reports.csv), [printed records](../printed.csv) and the [independent checker](../joint_check.py). The alternative magnitude uses displayed vertical coordinates, increasing downward. If n and a are the N and a offsets from the first vertex, and u is 14 times the printed division value divided by 1,141, the three alternatives are (a−n)u, au and printed + nu. Both plotted distances exceed two quanta throughout the eleven included pairs. The script recomputes [all minima](sensitivity.csv) over q in [1/3, 3] and checks the explicit example by interleaving the observations at q = 2. At the chosen gain it tests the least nondecreasing or single-peaked majorant directly. The six decimals in the CSV facilitate replay, not physiological precision.

Derived from the Czech Academy of Sciences, Institute of Animal Physiology and Genetics, [Full-field electroretinography data](https://doi.org/10.5281/zenodo.15130305), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Only recalculated summaries are provided.
