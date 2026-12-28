# Independent check of the strict visibility bounds

**None of the recorded rises requires a visibility explanation. All seven in reading 4 admit one under some assumptions.** This tests mathematical compatibility only. It cannot determine if grades were missed, estimate how often an eye was obscured, or establish true structural change.

The input is transcribed bilateral grade totals from [Shome et al., Figures A2d and A3a](https://doi.org/10.3390/biomedicines11072022), six mice, weeks 1–12. Per eye the recorded vitreous grade V ranges from 0 to 4, the observed structural grade S from 0 to 3. Exactly six eyes end at S = 3. The hypothetical structural score T = S + U is at most 4. U is an integer in 0…cap when V ≥ cut and zero otherwise. U can vary even at the same V. A changed eye-visit costs one whether U is 1 or 2.

A marked interval has a fall in total V and a rise in total S. To explain it strictly, both T must stay constant, neither S may fall, and every eye whose S rises must have a V decline. The last condition cannot be satisfied by a decline confined to the other eye.

## Reading 4

Cells give **maximum strictly explained intervals / minimum changed eye-visits at that maximum**. Every feasible minimum is zero intervals. A dash marks an impossible history under those restrictions.

| Across the complete history | Cap | V ≥ 1 | V ≥ 2 | V ≥ 3 | V ≥ 4 |
|---|---:|---:|---:|---:|---:|
| Free | 1 | 7 / 9 | 7 / 9 | 5 / 5 | 4 / 4 |
| Free | 2 | 7 / 7 | 7 / 7 | 7 / 7 | 6 / 6 |
| T never falls | 1 | 7 / 12 | 7 / 12 | — | — |
| T never falls | 2 | 7 / 10 | 7 / 10 | — | — |

The [complete table](proof.csv) labels three restrictions. Under **a**, a fall in T is allowed only where S fell in that eye. Under **b**, T never falls. Under **c**, opposite signs between eyes are forbidden separately for each of V and S. Conditions a, c and ac match the free extrema, and bc matches b.

### Why these numbers are tight

* Two marked rises of two points, M2 weeks 2→3 and M4 weeks 9→10, both start with V totaling 4. With cap 1, explaining each requires two eligible eyes. Cut 3 or 4 makes that impossible. With cut 1 or 2, both can be explained at a cost of two eye-visits each. Cut 4 also excludes M6 weeks 5→6, where V starts at 3 in total.
* If T never falls, three additional eye-visits need U. For M1, S goes from 1 to 0 at week 5. For M2 it goes from 4 to 3 at week 7 and stays at 3 in week 8. M1’s week 5 total V of 2 makes cut 3 or 4 infeasible even if zero intervals are explained.
* Readings 5–6 force at least seven terminal eyes at grade 3, contradicting the six-eye condition. Relative to the table, readings 1–2 have one more explainable one-point rise and cost one more changed eye-visit, while readings 7–8 have one fewer and cost one less. Reading 3 matches reading 4.

## Verification

This check was written from the plan and archived paths independently of the main solver. For each mouse it specifies every subset of marked intervals as exactly the ones to explain. It then searches full two-eye visit states by shortest path with nonnegative costs. Every successful witness is rechecked against the original sums and all restrictions. The only between-mouse coupling is the terminal count. The code examines all feasible allocations of that count, adds conditional extrema, and minimizes cost among maxima. There are no weights or probabilities.

Run `python -B proof.py` and `python -B test_proof.py` here with Python 3.10+ and the standard library. Both accept `--source DIR` containing paths.csv and readings.csv. The default is the sibling source folder. Only `proof.py --write` replaces the reference CSV. Tests compare exhaustive short histories, explicit same-eye counterexamples and the hand-count formulas across all 384 rows. Of these, 240 are feasible.
