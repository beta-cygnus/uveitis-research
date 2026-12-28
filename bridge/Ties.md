# What would broadening a decline-only archive review recover?

This exploratory check reuses the six animals in [Shome et al., Appendix A](https://doi.org/10.3390/biomedicines11072022). It concerns recorded scores over weeks 1–12. F combines the four fundus components. T adds vitreous V and retinal-layer R grades. Both include the fundus structural grade S. They are distinct ordinal sums. The figures below count changes in bilateral totals.

| Score direction | Weekly intervals | S increased | V decreased | Both |
| --- | ---: | ---: | ---: | ---: |
| F fell | 4 | 0 | 4 | 0 |
| F tied | 11 | 0 | 4 | 0 |
| F rose | 51 | 25 | 15 | 7 |
| T fell | 12 | 1 | 12 | 1 |
| T tied | 5 | 2 | 3 | 2 |
| T rose | 49 | 22 | 8 | 4 |

Adding the five T ties to a review of 12 declines recovers two bilateral examples, M3 at weeks 11–12 and M4 at weeks 9–10. The sole declining example is the disputed M6 at weeks 5–6. Four examples remain among rising totals, including M4 at weeks 7–8 where the V decrease and S increase must coincide in one eye. If V is already tabulated, reviewing all 11 V drops outside the original T declines recovers six more by construction. Prioritizing on V cannot demonstrate predictive accuracy for an outcome defined using V. The 66 intervals share six animals.

**Bilateral ties leave the eye-level interpretation open.** Among the 22 eye intervals in F ties, zero to eight can have S rising in an eye whose own F stays level. Among ten eye intervals in T ties the corresponding limits are zero to six. Each result retains those endpoints if the eye's score may also fall, if V must fall in that eye, or both. They are attainable limits, including offsetting changes when the S sum is flat. Different definitions can identify different eyes.

In the two T ties with increasing S, the first three fundus grades combined and R each reach or stay at their bilateral maximum. Neither subtotal can fall in either eye. Consequently S rising in an eye forces its F to rise. If its T stays level or falls, that eye must also have V falling. Whether this condition holds is unknown.

For example M4 at weeks 9–10 has T = 39 at both visits. Consider two hypothetical allocations into eyes A and B. In both, the first three fundus grades already sum to 12 per eye. R rises from 3 to 4 in A and stays at 4 in B.

* **Separate eyes.** S rises from 1 to 3 in A and stays at 3 in B. V stays at 1 in A and falls from 3 to 0 in B. T rises by three in A and falls by three in B.
* **Both eyes.** S rises from 2 to 3 in each eye. V falls from 2 to 0 in A and from 2 to 1 in B. T stays level in each eye.

Run `python -B bridge/tie_check.py` to see each mouse and tied interval in the [projection](../components/projection.csv). One eye's subtotal over the first three fundus grades ranges from `three − upper` through `upper`. The checker enumerates all allocations of S, V and R under caps 3, 4 and 4. The first five mice already require six terminal grade-3 eyes. M6 must end at S = 1 + 2 and contributes no ties. The checker keeps every attainable count vector by the endpoint eye states across consecutive ties. Untested intervening weeks permit any transitions, so separated runs can join freely. No observed laterality, field comparability or injury can be recovered by this enumeration.
