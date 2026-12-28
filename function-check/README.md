# Could these mouse records check repeated ERG measurements?

**No verified same-eye repeat series emerged from these three records.** A usable check needs persistent animal and side identifiers, a visit field, comparable ERG measures, quality flags and linked structural observations. These archives concern other retinal phenotypes. They illustrate how to audit linkage before considering a measurement comparison. They provide no estimate for uveitis.

## A failed check despite 100% numeric overlap

[Martins and Ribeiro, Mendeley Data v1 (2025)](https://doi.org/10.17632/cy9h3chr48.1) supply the coding for sex (1 male, 2 female) and genotype (1 WT, 2 NF1). In each workbook, columns A–C contain the local number, sex and genotype. **Every ERG number occurs in OCT, but 24 of 61 conflict on sex or genotype.**

| Result of comparing equal numbers | Count |
|---|---:|
| Both fields agree | 37 |
| Sex alone differs | 4 |
| Genotype alone differs | 12 |
| Both differ | 8 |

The [aggregate table](conflicts.csv) counts conflicts by ERG stratum. Columns `erg_n` and `oct_n` are the full marginal totals for each workbook separately. The 61 ERG records have 90 outcome fields ending in `_R`. The 84 OCT records have right, left and M columns. Neither workbook identifies visits or measurement quality. Numbered ERG columns cannot be read as scheduled visits.

The mismatch could reflect file-specific numbering or inconsistent metadata. Agreement in two common categories cannot establish identity for the remaining 37. No separate key was present in the [five-file record](https://data.mendeley.com/datasets/cy9h3chr48/1), including the OMR and two SRP workbook headers. The [related paper abstract](https://pubmed.ncbi.nlm.nih.gov/39952425/) describes the modalities. A search by title and dataset identifier located no public crosswalk. We could not verify the full publisher text. A stable acquisition key could change this decision.

**[Two further rodent archives](Additional.md)** report changes and tissue outcomes separately without a common eye key.

## Other records

* [García-Llorca and Eysteinsson, Zenodo (2026)](https://doi.org/10.5281/zenodo.24497907). S2, “Individual OCT data”, rows 2–3, describes 28 animals with column-order labels. S3, row 3, warns against equating assigned numbers across recordings. All 1,008 measurement rows (504 per age, 3 or 12 months) have empty acquisition IDs in K and unverified linkage in L. The assigned label sets are disjoint across ages. These are measurement rows, not 1,008 mice. Histology and bilateral diameter tables cannot recover this linkage.
* [Yang et al., Figshare v1](https://doi.org/10.6084/m9.figshare.30135337.v1). [Supplementary Tables S1–S7](https://figshare.com/ndownloader/files/57990199) give group summaries. The [paper](https://doi.org/10.1080/02713683.2025.2557590) distinguishes long-group ERG at week 9 from short-group ERG at week 6. Repeated structural assessments alone do not establish repeated ERG in the same eyes. This check covers the supplementary tables, not every image attachment.

## Offline checks

Run `python -B function-check/audit.py` from the project root to verify aggregate arithmetic only (standard library). To repeat the workbook checks, supply unmodified public files in this order. Options may be used separately.

```text
python -B function-check/audit.py --nf1 ERG.xlsx OCT.xlsx
python -B function-check/audit.py --mitf Table_S2_OCT_EffectEstimates_and_IndividualData.xlsx Table_S3_All_Electrophysiology_Source_Data.xlsx
python -B function-check/audit.py --myopia "Supplementary Tables.pdf"
```

Each optional check requires the recorded SHA-256 digest. The PDF option checks file identity only. Table interpretation was manual. No downloads or row exports occur. The aggregate counts and checks are derived summaries of the credited [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) sources reviewed 28 December 2026 UTC.
