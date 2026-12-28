# Can a second summary and more dates recover laterality?

**Even a full history of clinical grades for both eyes can be uninformative about the side assessed by histology if the side labels disappear.** In this example the plotted curves permit six fixed pairs of anonymous clinical histories, each with one nondecreasing eye and one with a fall of at least a point. Exchanging the complete left and right histories once for each selected rat changes how many right eyes fell from zero to six. Every day’s bilateral averages stay identical. This is a mathematical witness, with no assertion of actual label errors.

## What the two charts establish

[Crabtree et al., Fig. 1](https://doi.org/10.1371/journal.pone.0270972.g001) shows mean ± SE for bilateral clinical grades in 4, 5 and 5 rats. [Supplementary Fig. S2](https://doi.org/10.1371/journal.pone.0270972.s002) uses mean ± SD on a different calendar. Align main days 3–14 to supplementary days 10–21 using the stated seven-day offset. The supplementary axis skips day 9. Match printed dates, not consecutive column numbers from the start of the plot.

Under the [plan](Plan.md), **36 of 36** stratum-days allow the same underlying bilateral grades in both plots at ±2 pixels. On 32, just one sorted set of rat averages fits. The other four permit two, two, two and three sets, respectively. The same options survive at ±4. Reading the main bars as SD instead fits only 2 of 36 at ±2. Reading S2 as SE fits only 10 of 36. This supports the [earlier clinical interpretation](../../crab/README.md) but is a cross-check on one experiment.

## Count distinct animals with at least one fall

Condition on six positive structural **reader averages** at the end, distributed 4, 1, 1 from [Fig. 3c](https://doi.org/10.1371/journal.pone.0270972.g003). Count each animal once across all eleven consecutive intervals, keeping the same side over time.

| Decline in clinical grade | Both plots, days 3–14 | Means only, days 3–14 | Both plots, days 10–14 |
|---|---:|---:|---:|
| Any, right eye | 0–6 | 0–6 | 0–6 |
| At least one point, right eye | 0–6 | 0–6 | 0–6 |
| Any, bilateral average | 2–6 | 1–6 | 2–6 |
| At least one point, bilateral average | 0–4 | 0–6 | 0–4 |

The last column is an additional post hoc check because early minor fluctuations might drive the result. The stronger two-rat minimum has a simple full-window explanation. In the first stratum, all four terminal averages are positive. Two bilateral clinical averages are 0.5 at day 3. By day 5 none exceeds 0.25. Both must have fallen at least once. These are scores with uneven grade increments. A fall need not reflect biological recovery. Structural change was never measured by this comparison.

**Stop conditions.** The [article](https://doi.org/10.1371/journal.pone.0270972) identifies right-eye tissue, while a general statistics sentence also refers to bilateral histology. Withdraw the side conclusion if the latter applies. A reader average above zero does not require both readers to agree, as the [reader analysis](../../leads/crab/README.md) shows. Missing observations or a different score grid would require a new calculation.

## Numerical checks

For eye grades in {0, 0.5, 1, 2, 3, 4}, let q be four times the bilateral mean. Enumerate sorted vectors of q. On each chart compare the predicted mean bar and upper cap to the pixel rows in [clinical.py](clinical.py). For n rats, sample variance is (n Σq² − (Σq)²) / [16 n(n−1)]. Divide again by n for SE squared. Squared comparisons avoid rounding roots. Tolerances apply independently to plotted rows at fixed calibration, without a probability interpretation.

The dynamic program retains the possible sorted current grades of terminal positives that have **yet to fall**. Assign every ordered selection of that many grades from each admissible daily profile. Remove those newly falling. The remaining slots can always be assigned to other rats since their histories no longer affect the count. Permuting these anonymous labels does not change the available future assignments. Sum the attainable counts across the three fixed strata. A separate search holds both eye paths together, requiring no decrease on one side and a decrease of at least one point on the other during days 10–14. Swapping whole paths independently realizes every integer 0–6.

For source checks, the optional arguments `--main IMAGE.jpg`, `--deck SUPPLEMENT.pptx` and `--s2 S2.tif` verify the [PMC Figure 1 JPEG](https://pmc-oa-opendata.s3.amazonaws.com/PMC9387812.1/pone.0270972.g001.jpg), [Zenodo deck](https://zenodo.org/records/6430350) and [PLOS supplement](https://doi.org/10.1371/journal.pone.0270972.s002). The numerical SD readings use slide 3’s native 1366 × 964 PNG. The TIFF is a differently scaled presentation. Hashes verify the source editions only. Pixel readings and calculations adapted from Crabtree et al. and the linked Gilger supplement under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
