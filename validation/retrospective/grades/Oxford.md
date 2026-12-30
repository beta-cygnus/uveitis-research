# What would an existing grading framework need from an archive?

**Keep the date, eye, field and reference value for each observation.** Oxford Eye Hospital and University of Oxford authors [Abdalla Elsayed and MacLaren](https://doi.org/10.1016/j.xops.2026.101316) proposed VRMACS for inflammation after ocular gene therapy. For a [potential Bristol review](../../next/limits/bristol/Decision.md), a useful contribution would be checking whether the source records support those comparisons. The article does not establish Bristol adoption or grant access to an archive.

## Three checks against the original figures

* **Date.** In [Figure 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13470164.1/gr1.jpg), panel C labels the cell findings at three weeks. Panel D labels thickening at four weeks. The [caption](https://pmc.ncbi.nlm.nih.gov/articles/PMC13470164/#fig1) assigns both to four weeks. Leave their timing unresolved. Do not combine these observations into one visit without the original dates.
* **Eye.** [Figure 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC13470164.1/gr2.jpg) illustrates deposits. Its follow-up date and a common eye key across figures were not established. The public article XML lists three figures and no supplemental data attachment.
* **Function.** In the single-eye example in [Figure 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC13470164.1/gr3.jpg), best-corrected acuity changed by −14 then +13 letters, ending one letter below the first value. Low-luminance acuity changed by −26 then +20, ending six letters below. These changes are descriptive. The letter counts cannot supply treated-area microperimetry, a repeatability estimate or an ERG. The maps alone do not establish an accepted common test grid.

## Preserve the planned comparison

[Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13470164/#tbl2) distinguishes cells, retinal changes, microperimetry, autofluorescence, choroidal changes and deposits. Its choroidal row asks for change from baseline and comparison with the fellow eye when available. Record both references separately. The numerical inequalities for a choroidal increase leave equality at 10% unspecified on their own. Diffuse thickening is a separate route to the higher category. Ask how boundary values were handled before interpreting an existing code. The microperimetry row uses M in its heading and F in its grade labels. Preserve the source names and verify their mapping.

**A scale check in a different cohort.** In the [35 Ahn pairs](README.md), compare the observed percentage change from affected baseline B to follow-up E with the change computed using fellow baseline C in place of E. Their absolute difference is 100 × |E−C| / B percentage points. The median is **9.42 percentage points**. Sixteen of 35 discrepancies exceed 10 points and none equals 10. Counting identical profiles once gives a median of 9.69 and 16 of 34 above 10. A discrepancy exceeding 10 points does not imply a change of grade.

This [post hoc comparison](OxfordPlan.md) uses an anterior uveitis archive to show the numerical consequence of substituting references. It does not transfer a gene-therapy threshold to that disease, test VRMACS performance, assign a grade or demonstrate retinal injury. The Oxford illustrations and [primate evidence](NHP.md) are separate.

## Check the figures and calculation

Run `python -B -S oxford.py` for the printed-change arithmetic and saved summary. [The reader](oxford.py) accepts `--book PATH` for the original [Ahn workbook](https://doi.org/10.1371/journal.pone.0180109.s008) and `--article PATH` for the [Oxford XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC13470164.1/PMC13470164.1.xml). Optional `--figures PATH1 PATH2 PATH3` verifies the three linked files by digest. For a second visual reading, use `--labels` followed by the six letter counts from Figure 3, left to right, best-corrected then low-luminance for each panel. File identity cannot verify a visual interpretation.

Changes calculated from [Abdalla Elsayed and MacLaren (2026)](https://doi.org/10.1016/j.xops.2026.101316) and [Ahn et al. (2017)](https://doi.org/10.1371/journal.pone.0180109) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
