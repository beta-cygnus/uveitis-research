# How much better would detection have to be?

**One eye would need 15.5 times as many cells detected per unit of underlying burden for unchanged burden alone to fit the two counts.** In the other numeric eye the required ratio is only about 1.24. These thresholds are a property of a simple counting model. There is no measurement of clarity, light transmission, scan alignment, or true burden in these rows.

[Gutowski et al., Table and OCT methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC5361579/) describe right-eye measurements and counts averaged over three B-scans. We retain the [source's four-eye roster](README.md). The two entries with “0/0” at both dates are left unresolved. The 38 → 47 row receives a consolidation warning. It is informative about why a recording may not be comparable. Only **one eye** remains if both criteria are imposed.

| Right eye | Mean per scan, days 15 → 21 | Detection ratio needed with stable field and burden | Smallest fraction initially missed in that scenario | If detection at most doubles, part of the later count left unexplained per scan |
|---|---:|---:|---:|---:|
| EAU 1, late consolidation | 38 → 47 | 1.24× | 19.1% | 0 |
| EAU 2 | 4 → 62 | 15.50× | 93.5% | 54 |

## How to interpret the 15.5×

Model the count as burden × sampled field factor × detected fraction, with no false positives. If the field and underlying burden do not change, 62/4 is the required ratio of detected fractions. Even if the later fraction were one, the earlier fraction could be at most 4/62. Holding the early field and burden fixed, doubling detection predicts 8, an increase of four. It does not partition the observed rise of 58 if other factors change. For example, a 7.75-fold burden increase together with doubled detection would also fit 62 at constant field. At that later burden, the difference made by doubling detection would be 31. No study-specific bound of two has been measured.

The table reports averages. If they were rounded to the nearest integer from three integer counts, the most favorable counts for a stable burden in EAU 2 are 13/3 early and 185/3 late. The ratio still has to reach 185/13, about 14.23×. Under the broader ±0.5 assumption on each mean it need only reach 61.5/4.5, about 13.67×. If the field factor can also double, halve those requirements. Without any bound on the sampled field factor, no increase in burden is established. Changes in false detections or segmentation could also break this model.

**The most useful check is spatial.** Even a stable eye with no change in detection can produce the same two averages if just one of the three positions shifts to a dense region. In the [influential-scan analysis](Evidence.md), a later maximum below 29/31 of the later total would require at least two increases if all three positions were actually matched and the printed averages exact. No maximum was reported. Ask for existing section locations and per-section counts alongside the visibility grade. A known change in sampling positions would redirect the analysis immediately.

These increases do not replicate the original hypothesis of a **decrease** in inflammation with worsening injury. The authors describe day-21 outer retinal disruption in the two eyes, without an independent injury grade at each time or a matched ERG. [An independent rabbit comparison](../view/README.md) shows why a numerical count alone can be misleading. The [field review](../Visibility.md) explains why a masked composite cannot substitute for an independent visibility assessment.

## Calculation

Let a and b be the early and late counts, e the allowed absolute error on each printed count, F the maximum ratio of sampled field factors and G the maximum detection ratio. With no increase in burden, the required detection ratio is at least R = max(0,b−e) / ((a+e)F). The most favorable unexplained gap is max(0,b−e−GF(a+e)). A ratio R/G above one is a conditional lower bound on the burden ratio under that model. It cannot separate geometry, visibility, biology and technical change in these eyes.

Run `python -B -S detection.py` and `python -B -S leverage.py`. [240 sensitivity settings](detection.csv) use exact rational comparisons. Displayed file bounds round down to four decimals. The assumptions and calculations were chosen after viewing the published counts. Only the measurements and their flags come from [Gutowski et al. (2017)](https://doi.org/10.1167/iovs.16-20824).
