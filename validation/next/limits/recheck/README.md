# Did an independent archive close the same-eye gaps?

**Later on 30 December.** The [publisher attachment was recovered](../../../retrospective/shayan/README.md). We verified the body-weight and cell-analysis figures. It contains no eye-level crosswalk. The access record below refers to the earlier check. [Assignment limitation](../../../retrospective/Assignment.md).

**30 December 2026 UTC. No direct closure.** Two open workbooks add practical checks. In a mouse uveitis study, blindly joining the rows gives the *largest possible positive* association between two blinded scores in both groups. In an independent aging-rat archive, two additional zero columns can reverse the direction of a control ERG summary. The [electrical simulation](Control.md) then asks how much discrepancy remains under *every* possible cross-date pairing.

[Eligibility rules](../../../PLAN.md) · [Queries and access receipts](receipts.csv) · [Bibliographic matches](screen.csv) · [Control replay](Methods.md)

See the [additional review of component grades](Near.md) for an independent two-expert lead and why small total scores do not establish injury direction.

## Shayan first

The [NIH manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml), [three-object manifest](https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix=PMC13842756.) and [Europe PMC supplementary response](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13842756/supplementaryFiles) matched the 28 December copies byte for byte. The last response names an open-access limitation despite HTTP success. The [SD1 link](https://pmc.ncbi.nlm.nih.gov/articles/instance/13842756/bin/NIHMS2223742-supplement-1.pdf) returned an HTML download page here. Its PDF contents remain unverified. The two manuscript references to SD1 address body weight and cell analysis. Neither is an eye roster.

* [Europe PMC database links](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/42988249/databaseLinks?format=json) provided no database identifier. The linked grant or author search returned the [target paper](https://pubmed.ncbi.nlm.nih.gov/42988249/), [Zhu et al.](https://doi.org/10.1167/iovs.66.5.9) and a [review](https://doi.org/10.3389/fimmu.2026.1916577). Zhu is a [different series](../repeat/README.md).
* No [Crossref update](https://api.crossref.org/works?filter=updates%3A10.1016%2Fj.exer.2026.111312&rows=10), [DataCite DOI link](https://api.datacite.org/dois?query=relatedIdentifiers.relatedIdentifier%3A%2210.1016%2Fj.exer.2026.111312%22), [Figshare resource match](https://api.figshare.com/v2/articles?resource_doi=10.1016%2Fj.exer.2026.111312) or matching Zenodo result surfaced. A BioStudies lookup returned 404. The broader combined DataCite searches and OpenAIRE lookup did not complete successfully. The separate DOI and exact grant queries worked. Absence from a service cannot establish absence from the lab.
* Keep the [Shayan group calculation](../Contrast.md) conditional on identical accepted waveforms, roster and weights. Check each starting and follow-up voltage, eye, stimulus, reference, retained sweeps and trace quality against original records. One representative plot cannot define the denominator or an instrument tolerance.

## Q1 · Independent clinical and pathology ratings

[Wang et al., Figure 3A–B](https://insight.jci.org/articles/view/184072) report six observations per group, day-14 clinical grading and histopathological scoring, both blinded. Their [Supporting Data Values](https://pmc-oa-opendata.s3.amazonaws.com/PMC11981632.1/jciinsight-10-184072-s117.xlsx) file contains both score lists on separate sheets. `FIG. 3A` and `FIG. 3B` contain group headings and numbers in rows 3–8. Neither sheet has a side or animal key. The clinical score encompasses lesions and inflammation. The tissue score is a different measure at a terminal assessment.

**Stress test.** Suppose each group had six common units, ranked by each score with midranks for ties. Reorder the six histological ratings against the six clinical ratings. There are 30 distinct orderings in each group. Spearman correlation ranges from **−0.577 to +0.577** in the first group and **−0.822 to +0.822** in the second. Matching by row attains the upper endpoint in each case. That coincidence cannot validate the join. Negative associations are equally compatible with the two marginal lists. These finite extremes supply no probabilities or evidence for a true association.

Run `python -B -S ratings.py` here. Optional `--book PATH` checks the source digest, worksheets and exact cell values. This transcription and calculation adapt [Wang et al. 2025](https://doi.org/10.1172/jci.insight.184072), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Even a verified row order could establish at most a cross-sectional comparison here. Independent injury and inflammation readings across two visits remain missing.

## Q2 and Q3 · Coverage and recordings

* [Chen et al., 2026, Figure 1](https://doi.org/10.1186/s12974-026-03765-8) also studied vitamin D and experimental uveitis. The anterior and fundus images with scores are representative and do not provide Shayan’s eye keys, masked field coverage, or eye-specific ERGs. Shared topic does not identify the same cohort.
* [Lai et al., Figure 3](https://doi.org/10.1167/iovs.67.8.17) combine clinical scores, ERG and OCT in rats. Their disease ERG methods specify day 12. Later safety observations do not demonstrate a second accepted ERG for the same inflamed eye. The [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13348927.1/iovs-67-8-17_s001.docx) gives cellular and expression figures without a keyed longitudinal recording sheet.
* [Vats et al.](https://doi.org/10.1038/s42003-025-08242-1) provide baseline and week-8 amplitudes in an aging study. [What changed when we fitted them](Control.md). They offer a check on recording assumptions in an independent setting. No inflammatory-eye replication or masked field grading follows.

Outside these five queries, [a third workbook](Standalone.md) from Napier et al. fails a basic cross-check. Its stored A means lie outside the published axis even after sign reversal. We excluded those values from trough calibration.

## Other outstanding leads

[Ahmed’s parent record](https://api.datacite.org/dois/10.7910/dvn/ize4oa) still lists 12 related files, including the [ERG summary](https://api.datacite.org/dois/10.7910/dvn/ize4oa/aple6f). [Harvard’s service notice](https://support.dataverse.harvard.edu/status) still anticipated gradual restoration in the week of 4 January 2027. The standalone status request in the receipts gave 403, while the web view displayed the notice. [Crabtree’s Dryad record](https://datadryad.org/dataset/doi:10.5061/dryad.q83bk3jkq) still requires login. Its [version 4 manifest](https://datadryad.org/api/v2/versions/190061/files) lists six files. [Zhang](https://doi.org/10.1002/jbio.70301) remains a [request-based lead](../../zhang/README.md). [OpenAlex](https://api.openalex.org/works/https://doi.org/10.1002/jbio.70301) identified no repository full text and Crossref listed no new related record. Reopen on an accessible export or verified investigator-side analysis.

## Search accounting

Five [Europe PMC queries](receipts.csv) gave 207 records for paired-eye language, 73 for recording or exclusion terms, 37 for potential data files, 237 for visibility language and one in a separate recent-index screen. The union was **447 keys** after exact deduplication by PMCID, otherwise DOI. The queries deliberately reach related diseases. These are text matches, not 447 adjudicated experiments. We examined selected sources for visible eye keys, repeat observations, file headers or ratings. The [earlier 78-record register](../../../Evidence.md) remains separate. `python -B -S screen.py` checks the saved counts and query scope without a live service.
