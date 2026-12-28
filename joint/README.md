# When one missed category cannot explain a retinal score rise

**M6, weeks 7–8.** The bilateral vitreous grade V falls from 3 to 2. The OCT retinal-layer grade R rises from 3 to 5. At most one eye can start at V ≥2 because the two vitreous grades sum to three. If only an eligible eye can be under-read and at most one category can be missed, the earlier fully visible R total is at most 4. The later one is at least 5. **At least one eye's hypothetical R grade must rise.** The same-eye link to falling V remains unknown. For example, V could go from (2,1) to (1,1) and R from (2,1) to (2,3). The rise would then occur in the other eye.

This is a conditional measurement result from [Shome et al., Figures A2d and A3a–b, Tables 1–2](https://doi.org/10.3390/biomedicines11072022). R includes optical foci, granulomas and other retinal features. It can improve. The same model bounds the M6 R totals in weeks 6–11 by **2, 3–4, 5–6, 5–7, 4, 6**, forcing both a rise and a later drop. Neither visibility, irreversible injury nor electrical function is measured by this argument. Image selection, scoring differences and other error mechanisms remain possible.

## Two grades over the full histories

V, fundus structure S and R are sums of two eye grades. Among 66 consecutive intervals in six mice, 23 have a V fall. In 10 of those, S or R rises. Seven have an S rise and five an R rise, with two in common. M2 contributes three of the eight strict explanations below and M4 contributes two. Repeated intervals in a mouse share observations.

The main scenario allows a missed category separately in S and R at any eye-visit with V ≥2. Eligibility supplies no evidence for a miss. Compare **both** corrected grades in **both** eyes. Every observed rise must occur in an eye whose V falls. On other V declines with neither S nor R total rising, neither corrected score may rise in either eye. This last condition checks whether the explanation simply moves a rise to a neighboring interval.

| Counterfactual on each selected interval | Most of 10 compatible | Minimum distinct eye-visits corrected | Minimum corrected component grades at that cost |
|---|---:|---:|---:|
| Both grades stay flat, neither observed grade falls | 8 | 12 | 14 |
| Both can improve or stay flat | 9 | 13 | 15 |
| Allow improvement and drop the same-eye V requirement | 9 | 13 | 15 |
| Both flat with identical actual corrections in S and R | 0 | 0 | 0 |
| Both flat with one common correction clipped at grade 4 | 6 | 10 | 14 |
| As above, with both corrections zero afterwards in each rising eye | 4 | 5 | 6 |

All are attainable maxima. No misses at all is also compatible with the observed grades. The strict rule fails additionally at M6 weeks 5–6, where R drops 4→2 and V reaches zero, excluding any later miss under this premise. Dropping intervals touching those two weeks because of the disputed A2d caption leaves **8 of 9** compatible with no worsening. Dropping M4 leaves 7 of 8. Dropping M6 leaves 8 of 8.

**What a review could decide.** M2 weeks 6–8 have V totals 6→5→4 and R totals 6→6→7. Avoiding a corrected R rise on either decline requires at least one missed R grade at both weeks 6 and 7. If both eyes at week 6 were independently established free of such a miss, the no-worsening maximum falls from 9 to 8. One eye alone is insufficient. Relaxing the neighboring-interval restriction saves one eye-visit. Extending it to V ties when neither other total rises costs two additional visits. Distinct misses need not fall in the same eye across weeks.

## Limits that change the answer

* **Error size and eligibility.** Two missed categories at V ≥2 allow 10 of 10 intervals without worsening. At V ≥1 with one missed category, all ten require dropping the same-eye V rule. At M6 weeks 7–8 a two-point rise split into two one-point rises would require both V grades to fall, impossible with a one-point total decline. A synthetic +1 to week 7 V, +1 to week 7 R or −1 to week 8 R individually permits all ten. The plotted values at those two visits agree across all retained readings.
* **Coupling.** Equal realized offsets require identical changes in the two totals for both to be flat. No selected interval meets that condition. In the clipped model both grades receive the same potential increment, truncated at the upper limit. In two of the six compatible cases, an unchanged potential increment can exploit saturation. Thus a compatible grade pair alone need not establish improved visibility. Clipping S at three instead permits seven flat cases. Requiring no recorded opposing movement between eyes anywhere reduces that to six. The separate-error primary maxima and costs survive this latter requirement unchanged.
* **Source uncertainty.** Across all 96 pairs of whole readings satisfying the reported S limits there are 9–12 selected intervals. The same two M6 intervals prevent complete flatness. Only weeks 7–8 still resist when improvement is allowed. The broad readings are alternatives, with no weights or independent replication.

## Replay and interpretation

Run `python -B joint.py` and `python -B test_joint.py` with Python 3.10+ and the standard library. Both read sibling [source](../source/paths.csv) and write nothing. An optional `--base DIRECTORY` locates a different parent of `source/`. The paths derive from Shome, Mugisho, Niederer and Rupenthal (2023), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), through a separate graphical reading. [Plan](PLAN.md) and [single-endpoint model](../model/README.md).

At each visit enumerate per-eye allocations consistent with the three totals, recorded V and R ≤4, recorded S ≤3 and six eyes with final S = 3. Each eligible reading forces the minimum number of terminal threes for each mouse. The default fully visible grade is recorded plus a nonnegative offset up to grade 4. Keep one state per visit across consecutive intervals. Maximize compatible intervals, then minimize changed eye-visits, changed component grades and total missed points in that order. Unrestricted edges split the path into independent blocks. The no-opposing calculation carries the state across all 11 edges per mouse. Tests verify the primary maxima by arithmetic bounds and complete example paths over all 96 alternatives.

[`example.csv`](example.csv) contains a **constructed** no-opposing example under the nine-interval scenario. A and B label arbitrary sides. TS and TR are hypothetical corrected grades. [`readings.csv`](readings.csv) compares complete graph readings. In [`scenarios.csv`](scenarios.csv), `free` separates errors, `both` links positive corrections, `equal` forces equal offsets and `clip` shares a potential increment. Suffix 3 caps corrected S at three. Rules `flat`, `allow`, `weak` and `clear` refer respectively to the first, second, third and post-rise-clear conditions above. The source readings and examples carry no estimated probabilities.
