# Can a baseline mouse ERG workbook calibrate the trough?

**No.** Even when two eight-step electrical response blocks sit side by side, they need checks against the published figure before anyone subtracts or pairs them.

A targeted source-data search on 30 December 2026 UTC found [Napier et al., 26 October 2020](https://doi.org/10.1038/s41467-020-18961-0). This is an extra lead outside the five-query screen. [Supplementary Fig. 1, page 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC7589501.1/41467_2020_18961_MOESM1_ESM.pdf#page=2) reports baseline layer thickness for three mice and scotopic electroretinography for six mice per genotype at eight weeks. The investigators recorded both eyes simultaneously. The workbook supplies no eye and visit key to join the two measurements, nor a transparency grade. The main uveitis outcomes have no demonstrated linkage to these baseline recordings.

## Two checks before modeling

The [public Source Data workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC7589501.1/41467_2020_18961_MOESM3_ESM.xlsx) labels B–I and L–S in `Supp. Fig. 1` as scotopic A and B. The two blocks cover rows 26–31 and 34–39 for WT and Nod2KO respectively. The A cells use formulas referencing an external workbook. This check uses their stored values with no refresh.

* In **both** groups the third A row equals the fourth B row at every stimulus. The sixth A row matches the six-row B mean at all eight stimuli to within 10⁻¹⁰ in stored units.
* At the last stimulus (2.6 log cd·s/m²), the A block means are **+1,069.38** and **+901.94**. Every individual entry there exceeds +500. Panel d plots the two A means on a −500 to +100 µV axis. Even reversing the sign leaves them outside this range.

Those facts concern the archived export. Their cause and the underlying recordings remain unresolved. Exclude the pair from gain, trough and same-eye estimates. The check Bristol can reuse is to compare each waveform with its published axis and test for repeated entire curves or group means across channels before fitting a model.

## Reproduce

Run `python standalone.py` for the stored excerpt or `python standalone.py --book path/to/41467_2020_18961_MOESM3_ESM.xlsx` to verify its SHA-256, sheet and values against the original download. The excerpt uses numbers rounded to six decimals, with a 10⁻⁶ comparison tolerance. Only the original-byte run tests 10⁻¹⁰. Axis limits were read from the linked PDF.

Data adapted from Napier RJ, Lee EJ and colleagues, *Nature Communications* (2020), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The script selects and rounds the two ERG blocks. It does not reconstruct missing identities.
