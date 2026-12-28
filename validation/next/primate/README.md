# A linked clinical grade and thickness change, with one ERG visit

**Use this as an archive check.** A nonhuman primate ocular safety study has one readable same-eye example of opposing changes. It gives no evidence that retinal damage increased, or that function declined over that interval. This is a different setting from autoimmune uveitis.

## What the eye labels support

[Kiss et al., TVST 2021](https://doi.org/10.1167/tvst.10.1.34), [Table and Fig 2B](https://pmc.ncbi.nlm.nih.gov/articles/PMC7846953/#fig2) and [Supplement 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC7846953.1/tvst-10-1-34_s004.pdf). I selected A055 post hoc because its right eye was the only one described as having vitreous haze. Grade 1+ at month 12.5 left retinal detail visible. Resolution was reported by 17.5. Haze and vitreous cells are different measurements. No paired independent field quality rating establishes identical coverage.

| Month | Right vitreous cells | Left vitreous cells | Right central retinal thickness, approximate µm |
|---|---:|---:|---:|
|16|1|2|303|
|17.5|1|1|250|
|19|2|0.5|291|
|21|1|1|305|

In the last interval, the right score fell by one while the left rose by half a point. A summed score would hide the left increase. The apparent right thickness change of **+14 µm** spans +5 to +22 µm at ±2 pixels per marker, and −3 to +30 at ±4. The net change from month 16 is only about +2 µm. These are plot-reading assumptions. Segmentation variance, regional registration, measurement repeatability and actual changes remain unresolved. Thickness has no unique direction of damage. The authors report no significant structural variation. This selected example cannot estimate its frequency.

For review, use [the original PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC7846953.1/PMC7846953.1.pdf), page 8 in the PDF. In Fig 2B A055 right is red triangles, left blue squares. Use connected lines at the overlapping month 17.5 and 21 symbols, and the visit order in the Table. In S4 A055 right **switches to blue circles**. On its central panel in the embedded 2522 × 1042 image the last four centers are approximately (775,269.5), (791,295), (808,275), (829,268.5), from the top left. Zero and 400 µm are at rows 414.5 and 223. S4's other sectors were not pooled. [S3](https://pmc-oa-opendata.s3.amazonaws.com/PMC7846953.1/tvst-10-1-34_s003.pdf) pairs baseline with the final OCT. Its B panel calls both columns OD despite the left-eye wording. Do not transfer those labels.

## What survives loss of the ERG key

[Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7846953/#fig4) gives group full-field curves at 19 months. A different animal, K700, has bilateral multifocal data at 30 months. The first paper's functional results say A050 where its Fig 4 caption says A055. The roster includes A055, and the later paper agrees with that caption. Neither animal nor side is printed beside individual [S8 flicker amplitudes](https://pmc-oa-opendata.s3.amazonaws.com/PMC7846953.1/tvst-10-1-34_s008.pdf). There is **no same-eye ERG change** to calculate.

As a separate check, suppose each S8 symbol represents one eye and each animal contributes both eyes. Compare the smaller amplitude with 80% of the larger within each pair. This arbitrary screen measures cross-sectional asymmetry only.

| Symbols | Animals | Possible partitions | Animals meeting screen |
|---|---:|---:|---:|
|4 squares|2|3|1–2|
|6 circles|3|15|0–3|

These ranges survive independent ±2 or ±4 pixel allowances for marker centers. In particular, the tallest square's partner can be at most 67.3% as high even allowing ±4 pixels and half a pixel for the common zero. **At least one animal has a contrast, but assigning it to A055 or to its right eye is unsupported.** No statistical comparison between groups is intended.

Run `python -B -S check.py`. The checker takes manual readings from the S8 embedded 1301 × 832 raster. Axis rows 685.5 and 86.5 correspond to 0 and 80 µV. The two lowest squares touch and a bar overlaps one marker. Their estimated centers use the roughly 25-pixel symbol width. The tallest-square argument only needs the top two. Approximate eye means of 33.06 and 43.88 µV agree with the printed 33.1 and 43.9. Printed moments are a check, not constraints on the perturbations. The code enumerates unordered pairings, varying each member toward or away from its partner. Each symbol occurs once per partition, so these extrema can coexist under independent reading boxes.

[Gelfman et al., Figs 7–9](https://pmc.ncbi.nlm.nih.gov/articles/PMC8060718/#f7) explicitly credit Kiss et al. for the reproduced panels. Count these data once. Kiss et al. also identify earlier overlapping follow-up through month 12.5 in reference 20. This note reports new arithmetic on published factual measurements. The [original article](https://pmc.ncbi.nlm.nih.gov/articles/PMC7846953/) is CC BY-NC-ND 4.0. No source images are redistributed.
