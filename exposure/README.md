# How much of a “new” mark was already recorded?

**On 16 unchanged fundus photographs, a reader marked 297 microaneurysm regions on rereading that touched no earlier microaneurysm mark by that reader. Of these, 163 overlapped a different earlier label.** This is an annotation comparison. There was no new visit, change in the photographed retina or measured increase in clarity.

## An independent check on the location

In the [MAPLES-DR variability study](https://doi.org/10.1038/s41598-026-53558-5), senior readers S1, S2 and S3 manually marked four lesion classes on 51 photographs. Only S1 among these three repeated 16 photographs with software suggestions. Use those 16 images, S1's original labels, and S2 and S3's first-phase manual masks. Require all three masks to share a pixel of the same class for corroboration of an S1 reread location.

| Earlier S1 coverage at each reread microaneurysm region | Regions | Also marked as microaneurysm by both other readers |
|---|---:|---:|
| Same class | 93 | 30 |
| Only a different class | 163 | 65 |
| None of four classes | 134 | 5 |
| Total | 390 | 100 |

The [primary question](PLAN.md) concerns the **five** among 134. They occurred on three photographs. All five lay completely inside software suggestions. Three on two photographs survived a stricter comparison requiring at least 25% joint coverage by the other readers and no original S1 mark within five pixels by maximum-axis distance. The nearest first mark was then at least 39 pixels away. Rotating the two-reader intersection 180° produced one match even under the stricter criterion. This spatial check has no calibrated error probability.

Reversing the comparison found 146 original microaneurysm regions untouched by any S1 reread label. Three were corroborated by both other readers and one passed the stricter check. The **exploratory** breakdown in the table found 161 of 163 different-label overlaps involved prior hemorrhage marks. Boundary changes, merging, splitting and label disagreement can all create overlaps. Connected regions are not verified lesions or independent observations.

**Archive implication.** Before calling a finding new, compare the same location across all relevant labels on the original image. Record whether it was previously under a different label, unmarked, or outside the readable area. These data cannot isolate a software effect, establish truth, or measure what became visible through clearing ocular media. Readers had previous experience with the source images, and viewing adjustments were not standardized.

## Separate same-day comparison

[Unno et al.](https://doi.org/10.1159/000528251) report 26 same-day paired eyes from 23 people with branch retinal vein occlusion. This subset comes from a wider 44-eye study. The authors required good-quality images with visible second-order retinal vessels for this comparison. Two masked readers graded vessel whitening with adjudication. In [Supplementary Table 1](https://doi.org/10.6084/m9.figshare.21694847.v1), the multicolor grade exceeded the color-photograph grade in seven eyes. **Only two** crossed from invisible to slightly visible. Five went from slightly to clearly visible, 19 were unchanged and none decreased. These are paired eye-level grades across different imaging systems. They provide no localized masks, isolated exposure contrast or uveitis validation.

## Reproduce

* `python -B -S verify.py` checks the [four-class counts](overlap.csv), [label breakdown](labels.csv) and paired table with Python 3.10+.
* To rederive results, use `python -B verify.py --zip PATH_TO_ZIP --docx PATH_TO_DOCX`. Either input may be omitted. The ZIP replay needs NumPy and Pillow. `python -B test_masks.py` checks eight-neighbor connectivity, edge handling and prior coverage. [Code](masks.py) uses original 1,500 × 1,500 grids and identical image keys. A single common foreground pixel suffices before the stricter check. No rescaling or photo files are used.
* The digest-pinned inputs are `LesionVariabilityStudy.zip` in [Lepetit-Aimon et al., Figshare v3](https://doi.org/10.6084/m9.figshare.24328660.v3) and the [Unno et al. supplement](https://doi.org/10.6084/m9.figshare.21694847.v1) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The ZIP record did not specify a license in the metadata checked. Only original calculations and aggregate counts are included here.
