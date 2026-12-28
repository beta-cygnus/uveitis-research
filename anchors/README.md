# Bristol's worked OCT eye has overlapping endpoints

[Chu et al., Figure S4](https://doi.org/10.1371/journal.pone.0063002.s004) identifies a single eye. Its six non-disc scan strips appear both in the vascular panel C and under the structural grid in D. The authors allow vascular abnormalities to count toward the latter measure.

**All 10 abnormal vessel arrows occupy distinct structurally abnormal sectors.** Two of the six normal vessel arrows also occupy sectors marked abnormal. Thus **10 of the 40 affected sectors** contain a marked abnormal vessel. The display cannot say whether those ten sectors would still qualify for another reason. A normal vessel can lie beside other pathology. This is one illustrative eye with no linked follow-up or electrical measurement.

**Implication for archive analysis.** A vascular score and a structural score using this rubric can share an observation. Preserve separate field labels and, if available, the reason each structural sector was counted. The composite alone cannot establish agreement between independent tissue damage and inflammation assessments. Subtracting the ten shared sectors would assume vascular appearance was the only abnormality in each.

## Source arithmetic

The source labels give a vitreous count of 64, two disc readings of 1941 and 2101, 10 of 16 affected vessels and 40 of 60 affected sectors. Applying [Table 1](https://doi.org/10.1371/journal.pone.0063002.t001) with the study's illustrative disc reference of 1695 yields 64 + 35 × (2021/1695)² + 300 × (10/16) + 1.5 × 40 ≈ **361.26**. This derived total depends on the reference. Holding the other components fixed, one changed vessel label moves the total by 18.75 points and one sector by 1.5. A single location could contribute to both terms. The worked example gives no key for joining it to the 31 eyes in Figure 5.

## What remains unlinked

* [Chu, Figure S3](https://doi.org/10.1371/journal.pone.0063002.s003) specifies longitudinal follow-up of one eye within each column. That wording cannot establish common identity across columns or a link to S4. [Figure 3](https://doi.org/10.1371/journal.pone.0063002.g003) matches vascular features to tissue in an eye. The paper supplies no matched ERG. The related [thesis reports repeated ERG in the OCT cohort](../validation/reference/README.md). The group comparison remains unlinked to specific eyes in these figures.
* [Chen, Figure 3](https://doi.org/10.1371/journal.pone.0063904.g003) follows one eye through changing OCT visibility and later thinning. [Table 1](https://doi.org/10.1371/journal.pone.0063904.t001) summarizes disease stages. [Figure 4](https://doi.org/10.1371/journal.pone.0063904.g004) presents ERG and morphology as means with standard errors for 13 mice. No key assigns an electrical response to the pictured eye.

## Replay

Run `python -B check.py` with Python 3.9+ to check arithmetic and sector overlap. It uses only derived annotations and the standard library. To verify the source, add `--tiff PATH` with the [original TIFF](https://pmc-oa-opendata.s3.amazonaws.com/PMC3653962.1/pone.0063002.s004.tif), NumPy and Pillow. The TIFF hash is pinned. The script tests the visible arrows, grid boundaries and sector colors. Printed labels and weights require manual inspection.

Coordinates are zero-based. Each C strip had its strongest sampled grayscale correlation with the corresponding D strip among all six candidates, 0.923–0.989 with a horizontal shift of −4 pixels. Search range was ±16 pixels in each axis. The overlap result holds under independent horizontal shifts of ±20 pixels per arrow, a graphical sensitivity check. It does not establish biological colocalization at cell resolution.

Source material © 2013 [Chu et al.](https://doi.org/10.1371/journal.pone.0063002), PLOS ONE, Creative Commons Attribution, and [Chen et al., 2013](https://doi.org/10.1371/journal.pone.0063904), PLOS ONE, CC0. The counts from colored annotations and calculations are an independent reading. Source figures remain with the publisher.
