# Finding repeat observations hidden in tables

The most useful new EAU evidence came from a **table stored as an image**. [Gutowski et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC5361579/) identify four right eyes on two days. This enabled a [detection sensitivity analysis](eyes/Detection.md), even though the table cannot provide a complete validation. A second example, [Mazza et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC6238985/), enabled a [within-animal comparison of two ways to report change](linkage/Rabbit.md). The measurements and animals belong to separate studies.

## What was searched on 28 December 2026 UTC

[Six requests](search/queries.csv) returned 210, 88 and 78 DataCite records and 163, 80 and 170 Europe PMC records. Their [union by identifier](search/index.csv) contained 344 deposit DOIs and 359 literature identifiers. There were 94 exact identifier matches to the [earlier ledger](../../ledger/index.csv). A version, article, supplement and deposit may each have their own identifier. Neither 703 nor the difference from the earlier ledger counts studies.

[Article coverage](search/captions.csv) records 358 PMC identifiers. E517 had only a DOI in this index. We parsed 211 XML records through Europe PMC and another 37 from the public NIH collection. For 110 only metadata were usable here. Missing XML says nothing about eligibility. The 248 reads yielded 316 table elements including 28 stored as graphics in 14 articles. We looked separately for evidence in those graphics, including E391 and E599 above. E623's [group comparisons](https://pmc.ncbi.nlm.nih.gov/articles/PMC4190858/) did not furnish the required linked records.

[Screening code](search/check.py) counts candidate labels, timing and clinical language in captions and abbreviated table rows, and visibility language in body text. It omits nonstandard structures, can count unrelated mentions and cannot establish a common roster. These counts prioritized manual checks. The [adjudicated register](../Evidence.md) is selective and includes prior work. There is no assumption that every record outside it failed the criteria.

## Where the deposit search helped

- **D100.** [72 minipig reports](https://doi.org/10.5281/zenodo.15130305) gave us an independent series of repeated right-eye ERGs and a [limited terminal tissue comparison](pig/Source.md). The [smooth response test](pig/smooth/README.md) shows which assumptions can change the answer.
- **D46 and D50.** The [mouse and sheep follow-up](Other.md) separates a one-time endpoint from a candidate longitudinal control whose records were unavailable.
- **D327 and D299.** The [supplement listing](https://api.figshare.com/v2/articles/14079711) and [figure listing](https://api.figshare.com/v2/articles/29621091) did not identify a usable paired preclinical export. D333 and D170 concern human examples. A caption does not establish a repeat animal key. [Selected metadata receipts](search/deposits.csv) preserve the exact records inspected.

The [additional veterinary](vet/README.md), [primate](primate/README.md), [visibility](view/README.md) and [equine](equine/README.md) checks distinguish what can be read from an individual eye, a representative example or a group. [Data repositories](repositories/README.md) and [Zhang](zhang/README.md) have separate follow-up notes. [Shayan](shayan/README.md) remains the first disease priority.

## Recheck the screen

Run `python -B -S validation/next/search/check.py` from the project root. This checks count reconciliation and links without a network. Optional `--xml folder1 folder2` verifies original bytes and recomputes the measures from files named by hit, such as `E391.xml`. The [Europe PMC route](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5361579/fullTextXML) and [NIH example](https://pmc-oa-opendata.s3.amazonaws.com/PMC5361579.1/PMC5361579.1.xml) can differ by version and serialization. Search responses change over time. Receipts describe this pass only. No full texts or image tables are bundled.
