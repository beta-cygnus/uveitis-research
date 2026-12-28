# Nine mistakes in exactly the right places

**A possible explanation need not be typical of a proposed mechanism.** All seven marked rises can coincide with unchanged structure in both eyes given exactly nine strategically placed, one-category misses. Randomly allocate the same nine misses among high vitreous grades and the model explains **0.27 of seven** on average. Even concentrating misses immediately before a vitreous decline in the same eye gives **0.91 of seven** on average under the reference eye assignments. No eye-specific visibility data are available to tell which placement, if any, resembles the experiment.

The target is strict. In one marked mouse-week the vitreous sum fell and the fundus structural sum rose. For an explanation by visibility alone, both hypothetical fully visible structural grades have to stay flat, neither recorded structural grade may fall, and every recorded rise must occur on a side with a vitreous decrease. The [full calculation](README.md) starts from six mice and 23 declining weeks in the [Auckland plots](../source/README.md). Averaging over selected assignments cannot estimate the true frequency of missed damage.

## Hold the number of misses fixed

Within each complete split, pick exactly nine different eligible eye-visits, uniformly without replacement. Add one hypothetical structural grade at each. The reference distribution weights equally all complete labeled eye histories with no opposing eye movements within either recorded component. This is a scenario. A stable bilateral grade then means neither eye moved. The sensitivity column also allows opposing movements or gives more weight to balanced or concordant eyes.

| Eligible eye-visits for the nine misses | Mean explained, out of 7 | Chance of zero within this model | Range of means across four eye assignment rules |
|---|---:|---:|---:|
| All 144, a negative control | 0.19 | 82.7% | 0.11–0.21 |
| V ≥2 | 0.27 | 75.1% | 0.16–0.35 |
| V ≥2 and falls next week in this eye | 0.91 | 35.4% | 0.39–1.18 |
| V ≥2 and falls below 2 next week in this eye | 0.73 | 43.7% | 0.39–1.06 |

The first three rows admit nine misses in every split. The last requires enough threshold crossings, leaving 99.981% of the reference weight. M1 weeks 11–12 goes from a vitreous sum of 7 to 6. Both eyes end at 2 or higher, making a full explanation of all seven impossible under the last rule. The last two rules condition on a future V change. Neither uses the direction of the structural change to select locations.

**Why use a second model?** Missing grades might be shared by both eyes at a visit or persist across visits. The first calculation fixes the number of misses. The second sets a probability at each eligible visit and lets the total vary.

## Hold the chance of a miss fixed

At V ≥2 give each eye a binary flag for a one-category under-reading. With independent flags and the reference split distribution, the conditional averages are as follows.

| Flag chance per eligible eye-visit | Missed grades among 144 eye-visits | Marked intervals explained among 7 | New hypothetical structural decreases across 132 eye intervals | Most favorable fixed eye split, expected explanations |
|---|---:|---:|---:|---:|
| 0% | 0 | 0 | 0 | 0 |
| 10% | 8.84 | 0.27 | 5.50 | 0.45 |
| 25% | 22.10 | 0.53 | 11.94 | 0.99 |
| 50% | 44.20 | 0.78 | 17.86 | 1.88 |

In the last column the entire eye split can be chosen in advance to maximize the expectation. The positions of actual misses cannot be chosen afterwards. At 10%, the model also turns 0.40 recorded **eye-level** disagreements into ties and creates 0.89 new disagreements elsewhere on average. An assignment that flattens some grades can produce implausible changes elsewhere.

**The forced example explains the role of assumptions.** M4 at week 7 has both eyes eligible, and neither remains eligible at week 8. Under the reference split rule one eye had a one-point structural increase and the other stayed flat. Only the rising eye can have a missed grade. With independent flags the conditional chance is therefore p(1−p), or 9% at p = 10%. Sharing one draw between both eyes for a fraction ρ of visits multiplies this by (1−ρ). This is algebra conditional on a model. The example supplies no estimate of p.

At 25% the mean number of explained intervals falls from 0.53 to 0.26 when sharing and persistence are both set at 80%. If T can never decline, the corresponding values are 0.81 and 0.12. The latter restriction retains less than one millionth of the original weight in both examples. [The independent reconstruction](../sensitivity/README.md) explains the selection problem. A model with a strong assumption about tissue history changes the population being averaged over.

## Why these calculations matter for a lab

A verified earlier view in either eye for M2 week 2 or M4 week 9 could disprove the most flexible one-grade explanation. If anonymous grades alone survive, there is no basis to assign actual corrections. Look for quality scores, field coverage, areas marked unreadable, independent reads and function records. [A separate coverage model](../fields/README.md) shows how hiding only a small area over a lesion can cross an area boundary. [Optical studies](../clarity/README.md) cannot set the probabilities for this experiment.

## Model and replay

These are post hoc sensitivity calculations. See the [probability plan](SIMULATION-PLAN.md) and the [fixed-budget extension](BUDGET-PLAN.md). The four weighting rules are uniform over all histories, uniform over histories excluding opposing movements (“together”), or two reweightings of the latter. “Aligned” multiplies a visit’s weight by four when both higher grades are on the same side. “Balanced” halves the weight for each point of left–right difference in either grade. Visit weights multiply across each complete path. No rule was learned from the plots.

For the fixed budget, condition on a path with D eligible eye-visits. The seven marked intervals use disjoint visits. Enumerate the success and failure subsets in each four-slot interval. Count the remaining possible selections by binomial coefficients, convolve over intervals and mice, then divide each D-specific contribution by the number of K-subsets of D before averaging over the compatible paths. [placement.csv](placement.csv) covers 208 settings. The 0–7 columns are probabilities for the count of strictly explained intervals.

For the binary model, ρ is the probability of drawing one common flag for the two eyes during a refresh. Otherwise draw two independent flags. Start with that joint distribution and keep the previous pair with probability α each week, refreshing otherwise. The flags exist in every week but affect only eligible grades. Months, visits and eyes are never treated as additional animals. Compression to the success conditions at marked visits preserves the joint probability via the intervening Markov transitions. Exact finite summations use floating point. [chance.csv](chance.csv) contains 1,344 settings, [distributions.csv](distributions.csv) and [intervals.csv](intervals.csv) give selected detail and [alternatives.csv](alternatives.csv) checks the six compatible readings. Favorable mean and favorable all are separate extrema.

Independent checks include [80,000 seeded, forward simulated cohorts](mc.csv) across eight scenarios, direct subset simulation on 10,000 eye histories and brute force on small cases. For exactly nine misses before a decline, the sampled mean was 0.909 with simulation standard error 0.0084, compared with 0.914 from the finite sum. The simulation error measures numerical precision only. A [second exact implementation](../sensitivity/README.md) checks 48 probability settings using integer weights.

From this directory run the following with Python 3.11 or later. The default checks are read-only.

```sh
python -B chance.py
python -B placement.py
python -B simulate.py
python -B test_chance.py
python -B ../sensitivity/sensitivity.py --model .
python -B ../sensitivity/test_sensitivity.py
```
