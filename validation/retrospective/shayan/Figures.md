# Does the publisher figure resolve the fundus discrepancy?

**No. The publisher’s dots and red curve agree with each other.** Their Reg-2.3 means differ from [the NIH author manuscript, P19](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) at weeks 10 and 12. The [publisher metadata](https://api.elsevier.com/content/article/PII:S0014483526004689?httpAccept=text/xml) confirms the article identifier. It contains no final Results text. This comparison does not establish what the final printed wording says or which record corresponds to the underlying data.

## Direct reading of [Figure 2B](https://ars.els-cdn.com/content/image/1-s2.0-S0014483526004689-gr2.jpg)

| Week | Reg-2.3 dots by grade 0 to 4 | Dot mean | Red line estimate | NIH P19 | Vit D-15 dots by grade 0 to 4 | Vit D-15 mean in both |
|---|---|---:|---:|---:|---|---:|
| 8 | 0, 3, 4, 3, 0 | 2.0 | 2.01–2.03 | 2.0 | 5, 5, 0, 0, 0 | 0.5 |
| 10 | 0, 1, 3, 3, 3 | 2.8 | 2.79–2.83 | 2.9 | 4, 5, 1, 0, 0 | 0.7 |
| 12 | 0, 0, 4, 1, 5 | 3.1 | 3.10 | 3.5 | 4, 4, 0, 1, 1 | 1.1 |

All six grade histograms match the [previous NIH image reading](../../../mouse/PANELS.md). With five complete bilateral pairs and equal animal weights, every eye has weight 1/10. Pairing alone cannot add the missing one or four grade points. Keep both readings and seek the original grades and aggregation rule before choosing an endpoint.

The publisher’s [Figure 3](https://ars.els-cdn.com/content/image/1-s2.0-S0014483526004689-gr3.jpg) shows an OCT score curve and dots for thickness changes. [Figure 4](https://ars.els-cdn.com/content/image/1-s2.0-S0014483526004689-gr4.jpg) shows example traces and amplitude changes. Neither supplies a cross-panel eye key, masked visibility scores or paired accepted absolute ERGs. These are versions of one report. The four-pixel sensitivity calculations elsewhere use the larger NIH image. The same pixel allowance on these smaller files would represent a different voltage range.

## Check the reading

The [source records](figures.csv) identify three JPEGs returned on 30 December 2026, measuring 811 × 516, 811 × 466 and 811 × 868 pixels, respectively. Origin is upper left. In Figure 2B the group centers are x = 330 and 390, 516 and 576, 709 and 769. Grade 0 and 4 lie near y = 483 and 356 for week 8, then 486 and 371 for the later weeks. Interpolate integer grades. Search ±24 columns and ±2 rows about each expected grade for dark disks of radius two, retaining centers at least five pixels apart. Every tested mean gray cutoff from 20 to 65 in steps of five gives the same counts.

For the red curve take the red excess over the larger of green and blue as the row weight in columns within two pixels of x = 136, 160 and 185. Apply cutoffs of 120, 140, 160 and 180. Calibrate against darkness-weighted tick centers near rows 484 and 344 in columns 22–24. Ranges report variation across these readings only. They are neither confidence intervals nor measured precision.

Run `python -B -S figures.py` here to compare the saved counts and NIH readings. To repeat the pixel check, use `python -B figures.py --images FIG2.jpg FIG3.jpg FIG4.jpg` with Pillow and the three unchanged publisher assets. No figure files are redistributed.
