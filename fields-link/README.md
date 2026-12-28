# Can an overall image pass stand in for lesion visibility?

**An overall pass can coexist with difficulty seeing lesions.** In 100 ultrawidefield photographs labeled uveitis, three ophthalmologists independently judged the same 74 photographs good overall. In **8 of those 74** all three also flagged low contrast. When the expert reviewed the readings, **10 of the 74** carried both labels. The [published grading rubric, Table 2](https://doi.org/10.1038/s41597-024-04113-2) defines this contrast failure by difficulty distinguishing vessels and lesions.

For an archive audit, preserve the original quality flag and add a separate decision on whether the target lesion and its border can be assessed in the same field at both visits. Record uncertain or unavailable views separately from absence. Compare results with and without requiring an adequate target view. A blanket exclusion for any artifact would discard many images that passed overall, without evidence that the artifact obscured the target.

## What the public labels show

We joined only image-quality annotations using the exact image key in two public spreadsheets from [He, Ye and Shen, Figshare v1](https://doi.org/10.6084/m9.figshare.26936446.v1). We checked all image keys for uniqueness and equality across the four sheets. The uveitis subset reproduces the five [published Table 4](https://www.nature.com/articles/s41597-024-04113-2/tables/4) margins. The within-image intersections below are our analysis.

| Specific quality issue | Expert overall good, n = 74 | Expert overall poor, n = 26 | All three readers each flagged the issue **and** passed overall, n = 74 |
|---|---:|---:|---:|
| Limited field | 3 | 4 | 2 |
| Low contrast | 10 | 19 | 8 |
| Uneven illumination | 3 | 10 | 1 |
| Artifact | 33 | 14 | 25 |
| At least one issue | 41 | 26 | 35 |

Issues overlap. The last cell allows each reader to have flagged a different issue. In the expert's 74 overall passes, 33 had no issue, 34 had one, six had two and one had three. Requiring a contrast pass would retain 64, requiring all four specific passes would retain 33. Neither retention rule was evaluated against structural damage.

* Each reader separately recorded low contrast among 11/75, 10/76 and 11/76 overall passes. Taking the majority label separately for each field reproduced all 500 final binary labels in the uveitis subset. The authors describe expert review, so this comparison does not validate the labels independently. Requiring the same two readers to each record both an overall pass and poor contrast still gives 10/74.
* These are photographs. The cohort label alone does not establish noninfectious disease, a person count, independent eyes or longitudinal links. An artifact does not identify its cause. The data do not pair quality with lesion detections, damage grades, measured media transmission or function. The 8/74 is **not a missed-lesion rate**. Do not transfer these proportions to animal images.
* In a separate [posterior uveitis study](https://doi.org/10.1038/s41598-026-54450-y), the two readers each rated about a third of lesions invisible on color photographs. Published margins cannot identify their exact overlap. [Agreement and selection checks](selection.md) address this ambiguity and a separate masked-reader study of atrophy in another disease.

## Reproduction

From this directory use Python 3.10+ with `python -B quality.py`, `python -B readers.py` and `python -B test_checks.py`. These run offline from any working directory when called by path. They check [cross-tabulations](quality.csv), [poor votes by expert rating](votes.csv), [joint judgments](joint.csv) and [conditional ranges](bounds.csv). The aggregate checks cannot independently recover intersections without the original sheets.

For optional source replay with openpyxl installed, use `python -B quality.py --books DIRECTORY` containing only `Ground Truth.xlsx` and `Individual Quality Assessment.xlsx`, or `python -B quality.py --zip PATH_TO_EXISTING_DATASET_ZIP` for an existing local archive. The verifier reads only the two named members, checks workbook SHA-256 and compares all aggregate tables. It has no network or write operations.

[Public manifest](https://api.figshare.com/v2/articles/26936446) lists file 49014559, one 9,018,811,972-byte ZIP. We read just the directory and two compressed quality workbooks via exact public byte ranges. The two members begin at ZIP local-header offsets 30,350 and 52,174 and have compressed lengths 21,777 and 50,845 bytes. We verified both CRCs and uncompressed lengths (29,156 and 70,042 bytes). We did not retrieve retinal images or the demographic workbook. No row-level data are distributed.

Quality summaries derived from [Shucheng He, Xin Ye and Lijun Shen (2024)](https://doi.org/10.6084/m9.figshare.26936446.v1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes comprise restricting to uveitis-labeled images, comparing the four sets of grades and publishing aggregate counts.
