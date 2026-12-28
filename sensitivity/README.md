# Do structural trajectory restrictions change the result?

**Even the direction depends on how errors persist.** At an assumed flag rate of 25% in each eye, banning all decreases in the hypothetical fully visible score moves the expected count from 0.527 to 0.812 of seven under independent errors. With strong bilateral sharing and persistence, it moves from 0.258 to 0.123. The restrictions retain exceptionally little of the reference distributions. These are **conditional model weights**. They cannot estimate how many real observations were missed.

## Check against the recorded totals

This uses the nominated reading of [Shome et al.](https://doi.org/10.3390/biomedicines11072022), six mice, 12 weeks and 144 eye-visits. V and S are recorded vitreous and structural grades, split from bilateral totals. A flag at V ≥ 2 adds one hypothetical missed grade to S, giving T ≤ 4. Of 66 transitions, seven have falling total V and rising total S. A strict explanation requires flat T in **both** eyes, no S decrease and a V decline in each eye where S rises.

In this table, observed movements cannot oppose one another between eyes within either grade. Each allowed whole path has equal weight. Flags are independent. Each cell gives **expected strict count / expected missed eye-visits**. Retained mass is the fraction of the original joint weight across all six animals satisfying the restriction.

| Flag rate | Free T | No new declines | Retained | T never falls | Retained |
|---|---:|---:|---:|---:|---:|
| 10% | 0.267 / 8.84 | 0.319 / 3.28 | 0.00234 | 0.319 / 5.94 | 2.88 × 10⁻⁷ |
| 25% | 0.527 / 22.10 | 0.812 / 10.62 | 2.56 × 10⁻⁷ | 0.812 / 12.65 | 3.96 × 10⁻¹⁰ |
| 50% | 0.779 / 44.20 | 1.696 / 36.55 | 2.13 × 10⁻¹² | 1.697 / 37.08 | 1.16 × 10⁻¹⁴ |

“No new declines” permits T to fall only where that same eye's S falls. Both restrictions apply throughout the history, including unmarked intervals. They change the effective flag burden and the weighting of eye splits. In the dependent 25% example above, both sharing and persistence are 0.8 and the never-fall restriction retains 8.08 × 10⁻⁷ of the initial weight. Low mass measures tension between assumptions. It gives no test of the biological plausibility of decreasing scores.

## What should change in an archive decision?

* **Check the selection mechanism.** V helps define both a target event and where mistakes can occur. Removing the V gate while matching the expected number of misses under free T gives 0.180, 0.343 and 0.444 expected strict events at the three corresponding burdens. The V gate favors an explanation in this comparison. The exercise also permits errors only upward in T. Conversely, isolated misses can look ineffective if visibility errors actually cluster at selected visits. Neither comparison calibrates visibility.
* **Ask which observations could disprove the explanation.** Under the equal-weight, nonopposing split law, M4 weeks 7→8 needs precisely one particular earlier flag. Both eyes start eligible and both end ineligible. Its unrestricted strict probability is p(1−p)(1−ρ), entirely determined by inputs. A verified clear earlier read in the affected eye would be more informative. For all seven to be explained, both earlier eyes at M2 week 2 and M4 week 9 must each allow a miss. Check those linked source records first.
* The number of acceptable histories is sensitive to assumptions about laterality, flag dependence and how graded images were selected. Tiny values for seven strict explanations describe these deliberately narrow mechanisms. They cannot exclude optical bias, establish new injury or recover a posterior probability. Existing per-eye grades, visibility, field coverage and independent review are needed.

## Replay

```sh
python -B sensitivity.py --model ../model
python -B test_sensitivity.py
```

Python 3.10+ standard library. Use `--source DIR` to override the sibling source folder. Omit `--model` to skip comparison against the main CSVs. Only `--write` replaces [conditional.csv](conditional.csv).

The [plan](PLAN.md) describes the check. The implementation propagates exact integer weights over bilateral V, S and both latent flags for every week. Each state keeps the subset of strict events and cumulative miss weights. Flags persist together with probability α or redraw with probability 1−α, sharing a Bernoulli draw with probability ρ. Flags persist even where ineligible. Ratios are rounded only for output. All 48 free-T settings agreed with the main means, miss counts, count distributions and interval weights at table precision. Tiny histories were also checked by direct enumeration.

The CSV includes four split laws. **Uniform** permits all recorded splits. **Together** forbids opposing signs in either component. **Aligned** and **balanced** start from together, respectively favoring the same side having both higher grades fourfold per visit or halving the weight per point of bilateral difference in either grade. `p` identifies the reference rate. `flag_p` is the actual input, adjusted only for the independent ungated control. `n0` through `n7` give the distribution of the strict count. Mouse-week columns identify its component events by starting week. All probabilities condition on the recorded totals and chosen restrictions.
