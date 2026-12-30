# How much gain variation can we defend?

**No numeric upper limit for the Shayan recordings was recovered.** Use independent measurements to choose demanding examples. Only an appropriate local comparison could justify a limit for those recordings. A limit chosen because it makes a result look robust would be circular.

A [subsequent check of linked repeat data](intraday/README.md) found 13 human control eyes with paired ERG and OCT and a separate repeat series in rats. Individual variation can be substantial even if a group mean barely changes. Neither series calibrates the Shayan recording chain.

## Which numbers mean what?

| Evidence | Observed scale | Relevance and limitation |
|---|---|---|
| [Diagnosys amplifier support](https://support.diagnosysllc.com/hc/en-us/articles/212034406-Amplifier-Calibration) and [ISCEV guidance](https://doi.org/10.1007/s10633-023-09932-z) | The 10% tolerance on the support page concerns impedance. ISCEV describes comparing a known input with amplifier output including filter effects. | A clinical verification guideline is not a measurement on this animal experiment. Do not interpret the impedance percentage as voltage gain accuracy. |
| [Simultaneous rat corneal measurements](https://doi.org/10.1007/s10633-014-9459-5) | Across 25 locations on each array, inferior amplitudes were about 3% smaller than superior for both waves in the reported comparison. | A useful small spatial contrast. It is a regional average in normally sighted rats. It is neither an extreme nor lamp or amplifier drift. |
| [Brouwer et al., Table 2](https://doi.org/10.1007/s10633-019-09733-3) | In 200 people with noninfectious uveitis, median amplitudes at two electrode positions differed by factors of 1.12–1.19. The light-adapted 3.0 b ratio was 1.15. | An Espion E3 and real ocular inflammation make this instructive. The comparison uses human light-adapted DTL placements. Separate a and b medians cannot identify a shared gain in individual mouse eyes. |
| [Same-eye simultaneous contact lens and skin recordings](https://pubmed.ncbi.nlm.nih.gov/35304683/) | Authors estimated a 0.349 conversion from contact lens to skin. | A major hardware change. Do not include it as drift within a fixed setup. |
| [Stored traces and repeated trials](markers/README.md) | Splitting trials gave an apparent reciprocal scale up to 1.145 in a single exam. Moving just the positive peak by one sample changed the fitted scale to 0.954–0.969 on the **identical** records. | A model that infers gain solely from peak relative to baseline can be wrong. The same ratios can reflect marker choice, averaging, signal shape or noise. A finite sample maximum is no upper bound on future visits. |
| [Yamamoto et al., seven matched labels](evidence/README.md) | A single scale fitted the two age groups separately when every mean was allowed to differ by 10% from a fitted value. At 5% neither set of chart centers fitted. | These are light-adapted group means over time. Scale includes biological variation. The error tolerance addresses a different question from gain. |

The review looked for Diagnosys Espion and ERG known-voltage records, interlaboratory or artificial-eye tests, simultaneous electrodes, multi-location electrodes and repeat recordings. No per-session input/output record, electrode-position log or re-marked series for [Shayan](shayan/README.md) was identified. Lack of a public record says nothing about which checks were performed internally.

## Minimal check on site

1. Confirm that the absolute a and b values use the same final trace, sign and voltage reference at the same strength. Keep quality decisions and rejected records. Record the distribution of animals, eyes and study groups by session and channel.
2. If available, review the historical voltage checks with the same recording chain and filters, plus the reference-date checks. A bound for one date differs from a ratio across dates. For example, if both dates independently scaled voltages within 5% of target, their ratio could reach 1.05/0.95 = 1.1053. Include any other contributions separately and explain their evidence.
3. Distinguish changes shared by the entire visit from those specific to a channel, group or eye. A separate drop in effective light reaching the retina can change a waveform’s shape. Do not load optical visibility into a voltage multiplier. Preserve individual strengths.
4. If no limits are defensible, report how large a change would be needed to reverse the comparison. Provide no probability that it occurred. The [decision checkpoint](Relevance.md) sets the scope.

Examples in [the simulation](Bounds.md) are sensitivity scenarios. Most use a reciprocal ceiling G, which means a multiplier between 1/G and G, not a symmetric ± percentage.
