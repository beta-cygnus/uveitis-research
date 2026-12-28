# Can the graph identify how many eyes returned?

**No.** [Ward’s thesis, Fig. 4.4](https://research-information.bris.ac.uk/ws/portalfiles/portal/297442143/Amy_Ward_Thesis_Final_Edits_.pdf#page=150) reports 8–78 eyes per date. Even assuming identical counts at days 35 and 67, multiple counts admit the plotted means and ordinary eye-level sample SEMs. Matching counts alone would still tell us nothing about eye identity.

| Invented eyes per date | Day 35 mean ± SEM | Day 67 mean ± SEM | All four within |
|---:|---:|---:|---:|
| 12 | 1.437500 ± 0.202084 | 2.500000 ± 0.290311 | 0.01 |
| 14 | 1.428571 ± 0.202031 | 2.500000 ± 0.289467 | 0.001 |
| 21 | 1.428571 ± 0.202031 | 2.500000 ± 0.290217 | 0.001 |
| 24 | 1.427083 ± 0.202721 | 2.500000 ± 0.289849 | 0.001 |

The [four artificial examples](lattice.py) use totals between 4 and 16. Each total splits into four integers from 1 to 4. They require neither an assumed zero grade nor a loss-of-view code. These are arithmetic examples only. The reading tolerances are sensitivity choices in plot units, without statistical meaning. The 12-eye example misses the tighter tolerance only at the day-35 mean.

## How many counts survive necessary checks?

Treat each eye as the equally weighted average of four integer components. Allow component values from zero to the stated cap for this broader screening calculation. [Ward’s Table 2.2](https://research-information.bris.ac.uk/ws/portalfiles/portal/297442143/Amy_Ward_Thesis_Final_Edits_.pdf#page=78) prints rows 1–5, where 5 marks a lost view. Allowing zero is an assumption. A lost view does not measure retinal injury.

| Tolerance | Cap | Day 35 | Day 67 | Common candidate counts |
|---:|---:|---:|---:|---:|
| 0.001 | 4 | 28 | 35 | 10 |
| 0.001 | 5 | 28 | 64 | 25 |
| 0.01 | 4 | 70 | 41 | 40 |
| 0.01 | 5 | 70 | 71 | 70 |

For n eyes, let S and Q be the sum and sum of squares of each eye’s four-grade total. The mean is S/(4n) and the squared SEM is (nQ − S²)/(16n²(n−1)). Both sums are integers of identical parity. With S fixed, Q is smallest when totals are as equal as possible and largest when packed to the cap with at most one intermediate total. Passing these checks is necessary but may leave unattainable integer moments. Variable divisors, reader averaging and clustered errors could invalidate the screen. Use actual roster keys before drawing any conclusion about repeated eyes.

Run `python -B -S lattice.py`. The code uses thesis PDF page 150, vector form `/Meta389`, zero tick centre 46.926, 48 points per score unit, marker centres 115.45 and 166.93, and whisker half-heights 9.72 and 13.92. It tests the tolerance inequalities as exact fractions before formatting results.
