# Which archives permit an actual same-eye comparison?

**30 December 2026 UTC.** The [Kiel behavioural series](kiel/README.md) supports a new retrospective comparison in autoimmune uveitis. The [Oxford primate supplement](grades/sourd/README.md) and [Oxford mouse workbook](grades/orlans/README.md) support separate paired electrical analyses in adjacent conditions. The Oxford archives cannot fill the missing ERG columns at Kiel. We did not find an outside preclinical uveitis record satisfying the [joint requirements](../PLAN.md).

## Shayan and the other three leads

| Lead | Latest disposition | Evidence that could change it |
|---|---|---|
| [Shayan](shayan/README.md) | We recovered the publisher supplement and checked the [published figures](shayan/Figures.md). Neither supplies a source eye key. The [manuscript](Assignment.md) places each diet in a single cage. | Existing animal, side, time and recording keys would make individual trajectories testable. Additional independent assignment units would be needed for an effect separate from cage. |
| [Ahmed](../next/repositories/README.md) | The [12 named files](../../ledger/harvard.csv) include ERG results. A [service notice](https://support.dataverse.harvard.edu/status) anticipated gradual restoration in the week of 4 January 2027. Contents and linkage remain unverified. | Check the actual headers, compatible follow-up, eye and quality fields if access returns. File names cannot resolve them. |
| [Crabtree](https://datadryad.org/dataset/doi:10.5061/dryad.q83bk3jkq) | Public [manifest and figure review](../next/repositories/README.md). Dryad requires sign-in for these downloads. The report places histology at the end. | Confirm the roster and repeated independent injury assessments. A single terminal image cannot establish an increase. |
| [Zhang](../next/zhang/README.md) | The journal describes access by request. The conference record could overlap. No request was sent. | A keyed archive with comparable dates, component scores, source wave definitions and visibility would permit a decision. |

No private data were obtained from any laboratory. The [earlier access receipts](../next/limits/recheck/README.md) distinguish access failures from measured absences. The [additional university and animal records](kiel/Search.md) include a different Zhang paper.

## Where the eye key holds and where it stops

| Primary source | What is actually linked | Why it matters |
|---|---|---|
| [Chen et al., Figs 3–4](https://doi.org/10.1371/journal.pone.0063904) | Repeated OCT examples within an eye. The functional and structural summary pools 13 mice. | No common row identifies the example's ERG. [Later Figs 8–9](https://pmc.ncbi.nlm.nih.gov/articles/PMC6754184/#F8) reuse earlier displays. Count no second replication. |
| [Gumerson et al., Figs 4–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC13769326/#fig4) | Posterior images and inflammation points for eight eyes per group. Day 13 and day 20 panels show different regions. The ERG comparison uses representative traces and group summaries. | A dot and a trace cannot be matched by group or position. This is a relevant archive question for the authors. |
| [Ren et al., Fig 2D](https://insight.jci.org/articles/view/199587) and [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13134722.1/jciinsight-11-199587-s308.xlsx) | Eight animals with both eyes identified at month 1. **All 16 eyes** have grade 1 vitreous cells and grade 0 vitreous haze. Anterior cell grades differ across the two eyes in three animals. | Zero reported haze does not ensure zero recorded cells. Neither value independently checks the visibility of a particular retinal field. The two dates elsewhere on this sheet apply to other measures. The codes are local to this study. |
| [Corey et al., Figs 4 and 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC9404367/#fig4) | The same right eye goes from cumulative clinical score 0 to 8.75 by day 2. The posterior OCT example is labelled by group. | The [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9404367.1/tvst-11-8-17_s001.docx) defines grading. It cannot link that particular OCT to that eye. |
| [Story et al.](https://doi.org/10.1080/10717544.2025.2460671) | The authors report obstructed fundoscopy at one or more visits in 4 of 23 primates. | Availability depends on the modality and date. We cannot assign masked readability to the OCT fields or pair the affected views with ERGs. |
| [FDA review, printed pp. 18–19](https://www.accessdata.fda.gov/drugsatfda_docs/nda/98/20961_Vitravene_pharmr.pdf#page=20) | A male animal's left eye is explicitly associated with further b-wave reduction at day 64 and terminal inflammation and retinal degeneration. | A genuine same-eye narrative can still lack earlier injury, individual signed inflammation change, absolute pairs and visibility. A general statement about improvement cannot assign its timing or magnitude to this eye. This is a safety review outside the target disease. |

The [two-study overlap review](../next/primate/README.md) and [24-eye OCT analysis](foci/README.md) flag duplicate or potentially related material. A roster in [Chung et al., supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC8312020.1/Supp_TableS1.docx) cannot by itself produce signed, serial structural and inflammation changes. Keep different studies' local animal codes separate.

## Recheck the screen

This was a targeted search, with particular attention to autoimmune disease, two visits, bilateral keys, supplements and gross differences in inclusion. The register covers four Europe PMC searches and selected retrieved documents. The thesis search and the earlier project searches are separate. We did not screen every article in full. These counts measure retrieval, not independent cohorts or exclusions.

* [Four queries](search/queries.csv) returned 42, 108, 45 and 20 records. Two identifiers recur. The [213 distinct identifiers](search/candidates.csv) include 212 PMC articles and one preprint. The same [Sourd preprint](https://doi.org/10.1101/2025.07.31.667874) occurs twice and is a version of the Oxford study.
* [Versioned receipts](search/receipts.csv) cover 30 of those PMC articles plus six selected separately, five supplements and four regulatory files. A receipt records retrieval, without implying complete outcome extraction. The source files stay outside this repository.
* Run `python -B -S search/check.py` from this folder. With the originals, append `--originals FOLDER` to verify 49 files, including four query responses named SET-trial.json. Recreate each query via the [Europe PMC search API](https://www.ebi.ac.uk/europepmc/webservices/rest/search) with query, pageSize=1000, format=json and resultType=lite. Today's records and hashes can differ from the snapshot.
* For Ren, run `python -B search/ren.py WORKBOOK.xlsx` with openpyxl. [The check](search/ren.py) verifies the workbook digest, headers, merged animal cells and both eye labels in rows 3–18. No individual rows are distributed.

A missing grade, an unverified field and a true negative observation have different meanings. Even a search with substantially more matches would leave that distinction intact.
