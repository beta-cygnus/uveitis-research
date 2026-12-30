# Can a reading center judge one feature but miss another?

**In the MUST uveitis trial, 101 of 384 eyes assessable for an epiretinal membrane had no usable photographic assessment for macular edema.** That is 26.3% of the eyes that escaped complete photographic failure. This is an observed difference in assessability. It cannot tell us how many lesions were missed.

## Keep the target separate from image quality

[Altaweel et al., Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC5017967/#Sec13) report 479 baseline eyes, 437 photographed, 53 completely ungradable, 384 assessable for membrane and 283 for edema. The [Wisconsin grading manual, item 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC5017967.1/12348_2016_103_MOESM1_ESM.docx) carries a lost view forward into most feature fields. Subtracting the 53 complete failures from 154 missing edema grades leaves **101 additional eyes**.

By coincidence, the reported causes of the 154 missing edema grades also split into 101 and 53, respectively poor photography and confounding anatomy. The study does not establish that the 101 additional eyes correspond to the 101 photographic problems. [Graders](https://pmc.ncbi.nlm.nih.gov/articles/PMC5017967/#Sec6) were masked to treatment but could consult earlier photographs. The report supplies baseline counts and 77 repeat readings, without a public field-by-reader series across visits.

## What other reports from the same trial add

* **Agreement.** [Domalpally et al., Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC3824621/#T3) report 78 baseline OCT regrades. The quality score agreed in 69, membrane status in 61 and cystoid spaces in 64. If these are agreement counts over the same 78 scans, **8–17 scans** had agreement on quality and disagreement on membrane, and **5–14** had quality agreement and cystoid disagreement. For example, at most nine of the 17 membrane disagreements can lie outside the 69 quality agreements. Quality here concerns the thickness measurement. Agreement could include two readers who both found poor quality.
* **Different views.** [Kempen et al., Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3758459/#T1) directly cross-tabulate macular thickness and central leakage. Of 80 eyes with angiography listed as unassessable, OCT thickness was available for 54. Among 30 with angiography missing, OCT thickness was available for 19. Six eyes with missing thickness had a leakage assessment. These are different targets. This report has 436 measured thicknesses versus 434 in the baseline OCT grading paper. Keep each report’s denominators intact.
* **Loss at six months.** [Sugar et al., Results and Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3223264/#S12) describe 75 complete and 53 incomplete follow-ups. The latter include 36 scans insufficient for automated measurement, three ungradable scans, four missing scans, nine missed visits and one missing acuity result. These add to 128 eyes with baseline edema. A preceding paragraph lists 126 and divides 322 eyes into 126 and 194. That arithmetic is unresolved. The 128-eye breakdown is used only to distinguish reported reasons for follow-up loss.

## Independent field-quality example

In the [e-ROP reading center study, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC4910817/#T3), trained readers were masked to clinical findings, prior grading and the other eye. Intergrader agreement on quality ranged from 66% in the central retinal view to 81% in the temporal view in the reported 80-set sample. The study measured a different disease. These are ratings of specific views, without a transferable uveitis error rate.

**Practical check.** Keep separate fields for whether imaging took place, whether that view is readable, whether the target can be scored, the cause of failure, and the original reader judgments. Retain whether prior images were visible to the reader. These human studies cannot close [Q2](../../PLAN.md) for a preclinical series. No patient images were used.

Run `python -B -S check.py` for the [aggregate calculations](check.py). Add `--sources DIRECTORY` with the six [original files](sources.csv) under their original filenames to verify their fingerprints and key passages. The grading manual is read as text. Source checks were performed on 30 December 2026 UTC. Photographic counts adapted from [Altaweel et al.](https://doi.org/10.1186/s12348-016-0103-2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

[Separate comparison of usable fields, reference-positive and reference-negative calls](Detection.md)
