# Does an amplitude threshold identify functional decline?

**An illustrative 20% amplitude fall lies inside the reported variation between paired recordings under different recording conditions.** This check concerns measurement comparability. Neither Utrecht study supplies any missing data for the São Paulo eyes.

## Paired amplitudes in one session

[Brouwer et al., 2020, Methods and Table 2, pp. 202–205](https://doi.org/10.1007/s10633-019-09733-3) report 355 uveitic and 45 unaffected eyes from 200 people in a noninfectious uveitis cohort. The study compared two positions of a Dawson–Trick–Litzkow electrode. The lower lid recording always came first and the fornix recording second. Position and order cannot be separated. The [university copy](https://dspace.library.uu.nl/bitstream/handle/1874/439089/Brouwer2020_Article_EffectsOfDTLElectrodePositionO.pdf?sequence=1#page=5) reports within-eye first/second amplitude ratios.

For positive amplitudes, a second reading at least 20% lower requires a ratio of **1.25 or more**. The median across eyes was 1.12–1.19 and the upper quartile was 1.31–1.39 across four light-adapted b-wave conditions and the 30 Hz flicker response. Each endpoint places 1.25 strictly between these quantiles even allowing for rounding. For the light-adapted 3.0 b-wave alone the two figures were 1.15 and 1.33.

If all 400 eyes supplied positive pairs for an endpoint, a conservative bound is **100–200 threshold crossings** at that endpoint. Even assigning 45 crossings to unaffected eyes leaves at least 55 uveitic eyes. This calculation assumes the linearly interpolated quantile at rank 1 + (n − 1)p in ascending order. The median below 1.25 puts the 200th ratio below it. The upper quartile above 1.25 puts the 301st ratio above it. The report does not confirm the exact usable denominator and quantile convention for every condition. The assumption-free observation here is the position of the threshold relative to the printed quantiles. Do not sum across conditions or interpret the bound as a biological decline rate.

## Repeated visits and optical flags

[Brouwer et al., 2020, Methods, Results and Tables 3–4](https://doi.org/10.1111/aos.14401) assessed activity and recorded ERG on the same day at each visit. Sixteen eyes were excluded for a pupil-size difference over 1 mm. Of the 98 remaining eyes, ten had worsening **cone b-wave timing**. The authors separately tabulated a combined flag for lens or vitreous opacity or a small pupil.

* Among five eyes with initially prolonged timing that worsened further, the flag went from 0/5 to 5/5.
* Among five eyes with initially normal timing that worsened, the flag went from 2/5 to 1/5. Zero or one eye could have newly acquired the flag.

Thus **5–6 of ten** acquired a flag and **2–3 of ten** could be unflagged at both visits, conditional on complete flag counts within these two strata. The corresponding possibilities are paired, (5, 3) or (6, 2). The calculation uses only the worsened columns. Some percentages in other columns do not match their headings. The flag includes vitreous opacity and cannot establish image quality independently of inflammation. Timing changes cannot substitute for amplitude changes. Neither counts nor timing show that the flag caused the change.

**Archive implication.** Review comparability of existing recording metadata before interpreting an amplitude contrast. Keep uncertain recordings separate. The studies come from a shared programme and may overlap. Neither provides a calibrated animal threshold or a human same-eye longitudinal validation of inflammatory, structural and functional changes.

Run `python -B qualification.py` to replay the arithmetic from aggregate summaries. The 20% example tests an illustrative setting only.
