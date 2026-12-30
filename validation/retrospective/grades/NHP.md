# Can a falling cell grade coexist with a persistent retinal abnormality?

**One archived primate eye provides a conditional example.** [Ail et al., Figure 3A and Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC8844404/#fig3) identify the left eye of NHP39. The authors describe an outer retinal disruption by month 1 that persisted through month 5. If the clinical plot includes this eye at both visits, its vitreous cell grade must have fallen. No assumption about which of two early grade values belongs to the eye is needed.

For an archive review, the decisive missing item is whether that left eye contributed to the cell assessments at both visits. An OCT image at a visit does not establish that a separate grade was recorded. The study concerns ocular gene therapy in nonhuman primates. It supplies a relevant comparison for [Bristol's research question](../../next/limits/bristol/Decision.md), without replicating the experimental autoimmune uveitis model.

## The evidence in one figure

In [Figure 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC8844404.1/gr3.jpg), panel A labels the animal, left eye and visits. The Results identify two animals in the red group and describe a four-eye summary. Panel C labels the group and time, without marking each eye or giving a count for each assessment. The table below lists distinct visible red levels, allowing coincident marks.

| Clinical observation | Month 1 | Month 5 | What follows for an eye present in both columns |
|---|---|---|---|
| Vitreous cells | 1 or 3 | 0.5 | Lower grade, with cells still present |
| Anterior chamber cells | 0.5, 1, 2 or 3 | 0 or 0.5 | No rise |
| Posterior uveitis | 1 | 1 | Unchanged combined grade |
| Opacity | 1 or 3 | 1 or 2 | All three directions possible |

The four separate anterior chamber grades require four eyes at month 1 if each contributed one grade. This does not recover the vitreous cell roster. The study's posterior score of 1 includes both cells and a clear posterior view. It cannot establish independent masked gradability of the retinal location marked in A. The authors report persistence, without a separate serial injury score or evidence here of **increasing** injury. The source does not link comparable ERG traces to this comparison.

## What missing grades would change

With all four eyes at both visits, 14 assignments reproduce the two early vitreous levels and one later level. Every assignment gives a lower grade in each eye. This uses ordering only. It does not assume that one grade step has a constant physical meaning.

Dropping complete attendance, allow a blank for any of the four eye slots. Require each visible level to occur and allow no other measured levels. For the vitreous plot alone, 50 early assignments and 15 late assignments give 750 pairings. From zero through four eyes can be present twice. This is a conservative check of the dots in isolation, ignoring any further information about which animals returned. It does not estimate the probability of missing grades. **The eye-specific conclusion holds whenever the two named-eye observations are confirmed**, even if other eyes were absent.

The source article also describes later cells at the animal level. Its [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC8844404.1/mmc1.pdf) does not supply a missing eye-by-visit roster for this panel. Do not infer multiplicity from symbol size, treat ungraded eyes as zero or use the figure as a matched cohort.

## Verify

Run `python -B -S nhp.py` for the assignment calculation. For a pixel check, obtain the original [article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC8844404.1/PMC8844404.1.xml) and [figure JPEG](https://pmc-oa-opendata.s3.amazonaws.com/PMC8844404.1/gr3.jpg), then run `python -B nhp.py --article /path/to/article.xml --figure /path/to/gr3.jpg` with Pillow available. The [reader](nhp.py) checks file digests, selected text and the hand-read grade levels. In the 744 × 719 JPEG the vitreous columns are at x = 271 and 382. The rows for grades 0, 0.5, 1, 2, 3 and 4 are y = 496, 482, 469, 442, 414 and 387, with the origin at top left. For each level require at least two pixels in a 9 × 5 window with red exceeding both green and blue by more than 20, 40 or 70 intensity units. The result persists across all three cutoffs and one-pixel window movements in either direction on each axis. A hidden marker, unstated exclusion or mislabeled visit would still matter.

Only the numerical comparison and checks are provided here. The original figure belongs to [Ail et al. 2022](https://doi.org/10.1016/j.omtm.2022.01.011) under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/).
