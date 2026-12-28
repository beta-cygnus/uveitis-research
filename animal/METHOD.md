# Source audit and reproducible calculations

## Scope and selection

This targeted, exploratory search sought non-rodent ocular records that link media clarity, graded inflammation, retinal structure and quantitative electrical response within an eye. The [four exact Europe PMC queries](queries.json) returned 237, 276, 296 and 122 metadata records respectively in this snapshot. Search expressions overlap. Animal names in an abstract or a full text can refer to earlier studies. Of 40 selected animal papers, we could check machine-readable tables or captions in 31. These counts describe the search process only. This was neither exhaustive nor an independent validation sample.

The [rabbit clarity study, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13156737/#tbl1) gives within-individual correlations with ERG timing. The [rabbit saturation report, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7389522/#Tab2) gives group summaries. [Another primate study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12645065/) gives side-specific lesion scores and grouped focal ERG measurements. We retained [Liu et al. (2021)](https://doi.org/10.1186/s13287-021-02395-6) for the explicit case-to-curve reference, dated clarity observations, OCT outcomes and paired full-field traces. A separate inflammation grade is still missing.

## What each source supplies

* [Main study, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8314642/#Tab1) lists 14 eyes from 13 animals. Three eyes were comparison procedures. Eleven index eyes included case 4, lost at day 14. Ten remained, five per outcome group, one index eye per animal. Group A corresponds to cases 7–11, group B to 3, 5, 6, 12 and 13. These are post hoc outcome groups, in part defined by imaging. The bilateral animal had the index procedure on the left (case 8) and the other procedure on the right (case 14). All other index eyes were right eyes.
* [Additional file 1, Table S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC8314642.1/13287_2021_2395_MOESM1_ESM.docx) supplies the case keys in [eyes.csv](eyes.csv). A day-5 blur retained enough visibility for imaging. A clear-since entry is recorded without inferring the exact time the view cleared. The day-28 vascular leak and foveal atrophy fields preserve the printed yes/no answers. Leakage does not measure cells. An empty scar entry means the no-atrophy annotation was inapplicable. Outer nuclear layer (ONL) wording is grouped into maintained, slight or marked thinning, combining obvious and very severe descriptions in the last category. This qualitative grouping is our own.
* [Results and Figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8314642/#Sec15) supply the only explicit S2-to-trace key used, case 12 to B5, by the authors' statement and within-panel ordering. All other figure keys are blank. Only case 12 is flagged for the earlier lens opacity mentioned in the passage. Empty fields mean no assignment. The [follow-up description](https://pmc.ncbi.nlm.nih.gov/articles/PMC8314642/#Sec8) mentions preoperative recording. The figure compares the two eyes at day 28. The traces cannot be taken as before and after. The study describes a generally quiet anterior segment and vitreous on follow-up and separate [qualitative tissue findings](https://pmc.ncbi.nlm.nih.gov/articles/PMC8314642/#Sec17) on a subset. Neither supplies an independent, time-matched cell grade for each trace.

## Trace measurement

[Figure 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC8314642.1/PMC8314642.1.pdf#page=7) in the PDF has a 1609 × 2485 embedded raster. Origin is the upper left, indexed from zero. Each of four sets of axes contains four recording conditions. Read the midpoints of all contiguous runs darker than 145/255 in each vertical column from 6 to 285 pixels right of the vertical axis. The five curves remain distinct in all 4,480 sampled columns. Ordering is preserved within a plot. Using cutoffs of 80 and 220 changes the selected vertical coordinates by at most 0.5 pixel.

| Condition | Starting level or trough, horizontal offset | Peak, horizontal offset |
|---|---:|---:|
| DA 0.01 | Median of 6–24 | 55–170 |
| DA 10 | Lowest point in 9–58 | 62–170 |
| LA 5 | Lowest point in 14–57 | 58–130 |
| LA 5 at 30 Hz | Lowest point in 106–154 | 156–210 |

These windows were chosen after viewing the figure. The early horizontal level is an intra-trace reference. [marks.csv](marks.csv) stores absolute coordinates, leaving the starting x blank for a median. Let X and Y denote positive vertical excursions in the index and fellow eye, P and Q the corresponding spans across six vertical tick divisions. The paired graphical ratio is XQ/(YP). The printed amplitude labels match within each pair. The spans differ within pairs by at most one pixel, yet vary between groups. We make no conversion to microvolts. Absolute calibration, gain and electrode comparability require the original recordings.

Allow each vertical endpoint to move independently by r pixels. The lower ratio is `(X−2r)(Q−2r) / ((Y+2r)(P+2r))`. Reverse all signs for the upper ratio. Every denominator remains positive. Independent endpoint shifts give outer limits, without a sampling distribution or physical waveform error model. [common.csv](common.csv) reports the intersection of four B5 ratio intervals as a post hoc uniform-amplitude check. A second graphical read uses the [separate 642 × 992 JPEG](https://pmc-oa-opendata.s3.amazonaws.com/PMC8314642.1/13287_2021_2395_Fig3_HTML.jpg). It measures only the bottom trace from the last dark pixel in a column and a three-column moving median at four cutoffs. This checks rendering dependence on the same figure, without adding animals.

## Linkage and checks

[limits.csv](limits.csv) retains bounds for each channel, for all four simultaneously, and under both illustrative limits 0.8 and 1. The case assignment stays fixed across channels. A ratio is certainly below the cutoff if its upper bound is strictly below it and possibly below if its lower bound is strictly below it. The full pairing count is 5! × 4! = 2,880 with B5 fixed and 5! × 5! = 14,400 without. Omitting a case removes its contribution after assignment. It leaves the unknown row for that case unavailable to other animals. The independent test uses set sizes for the free rows within each group, adding the fixed row separately. No pairing weights or cross-group comparisons enter the analysis.

Default replay uses Python 3.11+ in this directory.

```sh
python -B animal.py
python -B test_animal.py
```

The optional original-source check uses Pillow and pypdf (tested with 13.0.0 and 6.21.4). Place the unmodified [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC8314642.1/PMC8314642.1.xml), [PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC8314642.1/PMC8314642.1.pdf), [DOCX](https://pmc-oa-opendata.s3.amazonaws.com/PMC8314642.1/13287_2021_2395_MOESM1_ESM.docx) and [JPEG](https://pmc-oa-opendata.s3.amazonaws.com/PMC8314642.1/13287_2021_2395_Fig3_HTML.jpg) under their original filenames in a local directory. Run `python -B source.py DIRECTORY`. SHA-256 hashes are in [source.py](source.py). The script checks the texts and graphic readings. Manual interpretation of the captions and case definitions remains necessary. Only an explicit `--write` regenerates tables in the source or analysis script.

Source observations © Liu et al. (2021), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived trace coordinates, classifications and checks are our own work.
