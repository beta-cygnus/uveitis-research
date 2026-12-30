# Why the linked records do not supply eye data

On 30 December 2026 [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/42988249/datalinks?format=json) returned three links for PMID 42988249. Two carried the labels `dataset` and `supporting_data`. Both were machine-extracted references (`tm_accession`). An exact DOI check against the [NIH author manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) shows what each one points to.

| Target | Matching reference | Actual subject |
|---|---|---|
| [10.20900/JPBS.20190008](https://doi.org/10.20900/JPBS.20190008) | R18 | Vitamin D and learning in mice |
| [10.5935/0004-2749.2023-0141](https://doi.org/10.5935/0004-2749.2023-0141) | R26 | Vitamin D status in human uveitis |
| [Altmetric](https://www.altmetric.com/details/207666253) | External link | Article attention |

The [OpenAlex query for the first and last authors together](https://api.openalex.org/works?filter=author.id%3AA5080943824%2Cauthor.id%3AA5042050339&select=id%2Ctitle%2Cdoi%2Cpublication_date%2Ctype%2Clocations&per_page=100) returned four records. Besides [the diet paper](https://doi.org/10.1016/j.exer.2026.111312) it found a [different intervention in chronic uveitis](https://doi.org/10.1167/iovs.66.5.9), a [retinal fibrosis preprint](https://doi.org/10.21203/rs.3.rs-9888803/v1) and a [review](https://doi.org/10.3389/fimmu.2026.1916577). None supplied a key linking animals to this diet study. The journal DOI returned no preprint match from [bioRxiv](https://api.biorxiv.org/pubs/biorxiv/10.1016/j.exer.2026.111312) or [medRxiv](https://api.biorxiv.org/pubs/medrxiv/10.1016/j.exer.2026.111312).

These [dated query receipts](links.csv) cover the specified indices. Other deposits or later changes remain possible. Reopen this lead for a new table, explicit release or source-confirmed crosswalk.
