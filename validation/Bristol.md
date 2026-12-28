# Which Bristol records could actually answer the question?

**The missing link is the original grading record.** The public Bristol imaging archives provide strong identifiers for selected images. The current source check found no exported series tying those volumes to separate inflammation, retinal injury, assessable field and ERG measurements over time. A single experiment with a preserved eye key and independently readable fields would be more informative than another run over all images.

## Local archive checks, 28 December 2026

We screened [Bristol DOI metadata](https://api.datacite.org/dois?query=prefix%3A10.5523%20AND%20%28uveitis%20OR%20uveoretinitis%20OR%20%22retinal%20inflammation%22%20OR%20electroretinography%20OR%20%22retinal%20OCT%22%29&page%5Bsize%5D=100) under prefix 10.5523. The query returned the two animal imaging records and [ASTUTE](https://doi.org/10.5523/bris.1arj60umgecrw2wdvusxcqk8od), a human trial. The date, exact terms and prefix matter. Unindexed internal records and other repositories are outside that result.

| Archive | What can be linked | What prevents an external test |
|---|---|---|
| [3D OCT Images of Murine Uveitis](https://data.bris.ac.uk/data/dataset/ypfrg4sz8jwi2ehjqjubbq526) | The [readme](https://data.bris.ac.uk/datasets/ypfrg4sz8jwi2ehjqjubbq526/README.txt) explains experimental batch, day, mouse and side. The folder index gives days 0, 2, 6 and 14 for TX12, and 0, 2, 7 and 14 for TX13. | No independent expert grade or ERG crosswalk in the inspected index. The much later examples in [Ward's thesis](../external/README.md) are from different eyes. An original eye key must also reconcile possible duplicated volume labels. |
| [OCT2Confocal](https://data.bris.ac.uk/data/dataset/1hvd8aw0g6l6g28fnub18hgse4) | The [readme](https://data.bris.ac.uk/datasets/1hvd8aw0g6l6g28fnub18hgse4/ReadMe.txt) describes 23 additional OCT folders and three paired eye labels, A2L, A2R and B3R. These give two mouse codes. The paired [directory](https://data.bris.ac.uk/datasets/1hvd8aw0g6l6g28fnub18hgse4/OCT-Confocal/) has day-24 OCT. | The readme places microscopy on day 25, while the [imaging paper](https://doi.org/10.1017/S2633903X24000163) describes day 24. Registered and enhanced projections cannot establish original optical transmission. The microscopy has no linked repeated functional measurement. |
| [Ward et al.](https://doi.org/10.1093/discim/kyaf019) | Longitudinal imaging and masked comparisons address relevant biology. | A transcriptomic dataset cannot supply the individual grading sheet. No evidence justifies joining these figures to TX12/13 by a similar date, name or laboratory. |
| [Langer et al.](https://doi.org/10.1016/j.ymthe.2026.02.018) | The [open article](https://europepmc.org/articles/PMC13154287) and [supplement, S8 and S13](https://pmc-oa-opendata.s3.amazonaws.com/PMC13154287.2/NIHMS2178743-supplement-Supplemental_figures.pdf#page=14) show representative ocular images and a blinded investigator delineating the vitreous region for automated quantification. | A masked boundary around a compartment does not verify individual detections, visibility of a retinal lesion or change in tissue. All 26 [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13154287.2/NIHMS2178743-supplement-Supplemental_tables.xlsx) sheet headings describe molecular analyses. The data statement points to GSE266332 and makes other raw data available by request. No individual eye export was obtained. |

The last study addresses a distinct form of ocular inflammation. The supplementary review used headings and captions for outcome availability. References to ERG as a gene symbol were not counted as electroretinography. Version 2 of the NIH archive contains the two files below. The separate Bristol thesis landing page was reachable but the PDF was inaccessible in this initial check. The [later review of §4.4](leads/README.md) confirms the distinction between early activity and later structural changes.

| Source | Bytes | SHA-256 |
|---|---:|---|
| Langer supplemental figures, 21 pages | 33,116,632 | `9ac13594091d10a687be0acd0cdad09405172e5898913b025cc0f72371c02ec7` |
| Langer supplemental tables, 26 sheets | 8,920,897 | `5bb6699576cfe6f5278bad70e9444847e2047766a5dac8926a1061d83355c904` |
| 3D OCT readme | 1,629 | `0453969a6f1d2ac732a8bb712ec4850df7bf15456ceb9c59cfbc2f84bb8b5234` |
| OCT2Confocal readme | 5,457 | `67e9b71ee3e3ce7cecab8323b344a0ffd0da6d24f81e2f5db000430b5786581d` |

## What to bring to the group

Ask whether the already recorded structural grades can be accompanied by a reader judgment on the **specific retinal field**. [Independent image labels](../fields-link/README.md) show that an overall quality pass can coexist with poor contrast for lesion identification. Preserve the cause of a lost view, including the Bristol grade-5 convention. If comparable ERGs exist, keep their actual side, date, condition, order if known and reason for missing recordings. An [external mouse example](../control/Holdout.md) shows why it matters which side becomes the index.

A retrospective test of the structural question can proceed independently of the functional question. Stop the functional claim if qualified paired responses are missing. No new procedures, identity transfer or public deposit of local lab records is needed for a site to run the [offline review](../Start.md). No access request has been sent.
