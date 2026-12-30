# What does the Shayan supplement contain?

**30 December 2026 UTC. The publisher’s supplement is now verified. It supplies no eye key.** The [publisher PDF](https://ars.els-cdn.com/content/image/1-s2.0-S0014483526004689-mmc1.pdf) returned a readable file after the [earlier access failure](../../leads/shayan/Methods.md). [Publisher metadata](https://api.elsevier.com/content/article/PII:S0014483526004689?httpAccept=text/xml) links the file’s article identifier to [Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312). The title and all nine authors agree.

* Page 1 lists two figures. Page 2 shows S1, group body weights from weeks −3 to 0, five mice per group. S2 shows cytometry illustrations. Its caption ends on page 3.
* The three pages and the PDF attachment list contain no animal-by-eye table, retinal image grades, masked field visibility or ERG amplitudes. The [author manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) references SD1 for these same two topics in P11 and P22. [PMC’s attachment URL](https://pmc.ncbi.nlm.nih.gov/articles/instance/13842756/bin/NIHMS2223742-supplement-1.pdf) still returned HTML here. Byte identity between the routes is unverified.

[Publisher figures 2–4](Figures.md) · [Allocation and interpretation](../Assignment.md)

**Decision.** Retire this file as a lead for eye linkage. Keep the [three validation questions](../../PLAN.md) open. A revised figure, source table or authorized local comparison would merit review against the original eye, date, grade and recording criteria.

[Source fingerprints](sources.csv) · [Offline verification](check.py). Run `python -B -S check.py` for the receipt check. Add `--pdf PATH` to verify a local copy. For a page-level text and attachment check use `python -B check.py --pdf PATH --inspect` with pypdf installed. The source PDF is omitted.
