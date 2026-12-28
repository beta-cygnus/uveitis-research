# Did every eye with fewer vitreous cells have a larger ERG?

**No.** In a published birdshot series, six people had nonzero vitreous grades in both eyes initially and both eyes recorded quiet later. Mean bright scotopic full-field electroretinogram (ERG) amplitude rose from **264.42 to 305.25 µV** across these 12 eyes. Yet **5 of 12** recorded amplitudes fell, in at least one eye of four people and in both eyes of one. Only one of the 12 fell by at least 25%. The records cannot show whether any fall exceeded that eye's measurement variability.

This exploratory check uses the [Table, Methods, Results and Comment in Sobrin et al., 2008](https://jamanetwork.com/journals/jamaophthalmology/fullarticle/420314), [doi:10.1001/archophthalmol.2007.49](https://doi.org/10.1001/archophthalmol.2007.49). The authors already described ERG deterioration despite inflammatory control. The additions here are the eye-linked counts, bilateral clustering, selection checks and sensitivity to the amplitude cutoff. These are descriptive comparisons in a selected human series.

## What the table permits

Use the two absolute bright scotopic amplitudes in µV for **the same side** within each published row. Count a strict decrease in the numeric vitreous-cell grade, with “Quiet” assigned zero. This is an arithmetic comparison, without applying a clinical activity rule. The subsets overlap.

| Selection | People | Eyes | Lower amplitude | Fall ≥25% | Rise ≥25% |
|---|---:|---:|---:|---:|---:|
| All | 8 | 16 | 9 | 2 | 6 |
| Any strict cell-grade fall in that eye | 7 | 13 | 6 | 1 | 6 |
| Positive to quiet in both eyes | 6 | 12 | 5 | 1 | 6 |
| Also final angiography grade 0 in both eyes, unambiguous labels | 5 | 10 | 5 | 1 | 4 |

* **Timing.** Use the printed Pre and Post columns. The 2 decreases and 6 increases at the article's 25% cutoff match the overall follow-up Results, which separately report 3 decreases and 3 increases at six months. Follow-up spans 12–55 months. Although ERG and fluorescein angiography (FA) were scheduled at six-month intervals, the table does not verify coincident dates for cells, angiography and ERG. Seven people had both eyes quiet at the end. One already had both eyes quiet initially.
* **Anatomy.** The FA scale combines leakage, edema and posterior retinal pigment epithelium atrophy. Only code 4 denotes atrophy. One final entry labels the right eye separately and also gives a different bilateral value. We excluded both eyes of that person from all FA checks. Of the 14 unambiguous eye pairs, none had code 4 initially and one had it later, with a large amplitude decrease but no strict cell-grade fall. None of the 11 with falling cells had final code 4. Other FA codes cannot certify absence of retinal injury. A final code 0 indicates no recorded leakage. These data establish no qualifying three-way event.
* **Dependence.** Omit one person with bilateral clearing and 3–5 of the remaining 10 eyes have smaller amplitudes. The Comment explicitly reports that two people also appeared in [Kiss et al., 2005](https://doi.org/10.1016/j.ophtha.2004.12.036). Without identifying them, removing any two of the eight leaves between **25% and 62.5%** lower amplitudes among the remaining bilateral-clearing eyes. The single ≥25% drop could disappear. Do not pool the two reports, treat the eyes as independent or train a predictor on three nondeclining cell grades.

## How much does repeatability matter?

The study reports a standard full-field method but no trace-by-trace acceptance, matched optical transmission, electrode-position checks or repeated lens grades. Cataract progression is mentioned. Vitreous cells and optical clarity are different observations. A smaller amplitude alone cannot identify retinal loss.

A separate birdshot study, [Knickelbein et al., Figure 2 and Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7334071/#T2), used left eyes from eight clinically stable participants 7–28 days apart. Its intervisit limits for the dark-adapted b-wave were asymmetric. Reusing only their rounded magnitudes as **illustrative stress tests** in the 12 eyes gives the following counts.

| External comparison | Fall cutoff | Falls | Rise cutoff | Rises |
|---|---:|---:|---:|---:|
| DA30 b-wave | 29% | 1 | 41% | 5 |
| DA3 b-wave | 39% | 0 | 64% | 2 |

The earlier table's bright scotopic field does not establish equivalence to either later recording condition. The small repeatability sample, equipment, visit separation and case mix preclude transferring a threshold or estimating false positives. Retain actual per-visit optical and recording-quality evidence when checking an archive.

**A closer quality check in another cohort.** [Brouwer et al., Methods and Tables 3–4](https://onlinelibrary.wiley.com/doi/full/10.1111/aos.14401) record media and pupil findings, including a pupil-difference exclusion that removed 16 of 114 eyes. Their [open supplement, Tables S1–S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC7496825.1/AOS-98-627-s001.docx) gives grouped ERG summaries, angiography by change in cone b-wave timing, and correlations. It supplies no matching eye-level set of amplitudes, media state and injury. These cohorts cannot be joined.

[Independent check of timing, overlap and thresholds](../validation/Overlap.md)

## Independent check

Run `node check.cjs` offline. This checks [aggregate counts](counts.json), overlap arithmetic and synthetic parsing only. The script requires no extra libraries. The counts were computed from the six relevant columns of the published table, ignoring duplicate display of the same table. No participant rows, identifiers or original documents are included.

To verify against the source locally, supply `node check.cjs --fields LOCAL.tsv` with exactly eight anonymous lines, no header, one per published row. Copy only the six tab-separated fields in this order.

1. Inflammation Pre, Post
2. Bright Scotopic Amplitude Pre, Post
3. FA Grade Pre, Post

Preserve OD (right), OS (left), OU (both), semicolons inside fields and the original conflicting FA notation. The script matches sides explicitly and checks every stored aggregate. It reads locally and prints no eye records. The optional source check is distinct from the default offline check. Keep any transcription local.
