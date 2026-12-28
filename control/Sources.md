# Source ledger and reconstruction

**Attribution.** Mouse measurements come from the [International Mouse Phenotyping Consortium](https://www.mousephenotype.org/), JAX, accessed 28 December 2026 UTC. [Release 25.0](https://www.mousephenotype.org/data/release) was listed at retrieval. [IMPC attribution and terms](https://www.mousephenotype.org/help/faqs/how-do-i-cite-the-impc/) · [Wilson et al.](https://doi.org/10.1093/nar/gkaf1148) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This is a selected and reorganized derivative of animal data. We joined exam records by mouse and visit, retained explicit sides, excluded unmatched records, formed a comparison group and calculated summaries. Neither study authors nor the data provider endorse this interpretation.

## Offline replay

The [compact table](mice.csv) retains the 5,321 animal keys, original b-waves, dates, matching fields and relevant selected eye categories. It contains **no human data**. Run from the repository root with a trusted checkout, Python 3.11+ and enabled assertions.

```text
python -B -S control/compare.py
python -B -S control/heldout.py
python -B -S control/test_cases.py
```

The checks enforce the input fingerprint, exact candidate ranking, disjoint mouse partition and derived tables. They require no extra libraries. An empty field denotes an observation outside the extract or unavailable for that mouse. For the reserved mice the eye fields were deliberately omitted. A literal `None` in the source litter field is an unknown code. Unknown litters cannot demonstrate family separation and are excluded from the family stress test.

## Check against the underlying observations

The [source manifest](sources.json) provides precise [EMBL-EBI queries](https://www.mousephenotype.org/help/programmatic-data-access/raw-experimental-data/), counts and SHA-256 digests of the ordered observation dictionaries. The [data service](https://www.mousephenotype.org/help/data-analysis/data-archiving-strategy/) tracks the latest release. Repeated pulls can change. The digest uses canonical compact JSON of the document array sorted by observation ID or dictionary parameter ID, with object keys sorted. It excludes transient query timing. The full original JSON responses are not republished. A site with a copy of those public responses can save them under the manifest keys with the suffix `.json` in a separate directory.

1. `v3erg-keys` selects JAX_ERG_003 parameter 012 without its numerical value. `opacities` asks for unilateral lens or cornea categories from early-adult eye procedures 001 and 003. `vitreous` checks for explicit abnormality. `dictionary` checks four ERG side labels and µV units.
2. The fixed candidate ranking uses metadata alone. It gives 263 cases with two candidates and six with one, with reuse. The manifest’s twelve `matched-*` queries cover the sorted 726 IDs in batches of 65. Of 5,482 observations, 2,759 are amplitudes. There are 714 eye exams, 726 ERG sessions and no duplicate specimen-parameter keys. Twelve nominees lack eye exams. Cross-checking external mouse ID, age, sex, sample group, litter, allele and zygosity prevents joins by row order. Age differences must agree with visit dates.
3. The four `reserved-*` query results cover the entire site for the four endpoints, including the original 726. The 20,151 rows represent 5,362 animals. All 2,759 previously selected amplitudes match by observation ID and record contents. The 41 animals lacking a left light-adapted entry are outside the fixed frame. The four parameters share JAX_ERG_003. Parameter suffixes 004 and 007 identify right and left dark-adapted b-waves, 010 and 012 right and left light-adapted b-waves. The older JAX_ERG_002 project sample of 43 mice with a matching structure record shares zero specimen IDs with this frame. Absence of shared identifiers does not imply independence between studies at one centre.
4. Run `python -B -S control/rebuild.py SOURCE_DIRECTORY`. This reads the specified raw files, verifies the locked record hashes and compares every value of the derivative. Explicit `--write` regenerates the derivative and writes the candidate list `matches.json` to the source directory. The [independent database implementation](sql/README.md), [calendar checks](../side-check/README.md) and [publication comparison](../order-check/README.md) specify their optional inputs. Their default aggregate checks are narrower than a raw replay.

## Limit of the measurements

The presence of a numeric b-wave in the experiment service does not establish complete field visibility, verified trace quality or repeatability. No baseline and follow-up ERGs were linked. The phenotype labels for non-selected eyes and clinical severity cannot be inferred. Keep the paper's [measurement definitions](https://doi.org/10.1371/journal.pgen.1011886.s003) and [quality checks](https://doi.org/10.1371/journal.pgen.1011886.s004) separate from a row-level acceptance decision.
