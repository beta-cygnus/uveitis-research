# A clearer vitreous and a smaller electrical response can coexist

**One published primate eye had a blurred but imageable vitreous on day 5, a clear vitreous from day 14, and foveal atrophy on day 28.** At day 28, each of four full-field electroretinogram (ERG) traces had a smaller excursion than its fellow-eye trace. This is an adjacent surgical cohort, separate from spontaneous or autoimmune uveitis. The comparison is between eyes at one visit. It cannot establish a decline from baseline, a new injury, or the reason for the difference.

[Liu et al. (2021), Additional file 1, Table S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC8314642.1/13287_2021_2395_MOESM1_ESM.docx) labels its clarity observations as postoperative inflammation. **The entries describe visibility.** There is no separate graded cell series here. The report describes lens clouding and foveal trauma during the procedure in this case. We found no corresponding day-28 lens grade. A clear vitreous does not establish clear optics throughout the eye. The authors also caution that localized foveal injury alone would be unlikely to account for a full-field abnormality.

## What is linked

The [main results](https://pmc.ncbi.nlm.nih.gov/articles/PMC8314642/#Sec15) explicitly identify case 12 with image B5 and a generalized reduction in the ERG. The [Figure 3 caption](https://pmc.ncbi.nlm.nih.gov/articles/PMC8314642/#Fig3) connects each of ten retinal images to the corresponding trace row. B5 is the fifth row in panel B6. Case 12 is **fourth** within its block in Table S2. Copying table order would assign it a different recording. Only this one case-to-row link is used.

| Day-28 condition | Index / fellow trace heights in print pixels | Ratio after scaling by axis span | Range with ±2 pixels per endpoint |
|---|---:|---:|---:|
| Dark-adapted 0.01, baseline to peak | 21 / 61.5 | 0.341 | 0.254–0.444 |
| Dark-adapted 10, trough to peak | 61 / 110 | 0.555 | 0.490–0.627 |
| Light-adapted 5, trough to peak | 53 / 105 | 0.505 | 0.440–0.576 |
| Light-adapted 5 at 30 Hz, central cycle | 40.5 / 90 | 0.450 | 0.380–0.528 |

Each row measures a different part of the waveform. Even at ±4 pixels the largest upper limit is 0.706. A [second read of the journal JPEG](web.csv) gives ratios within 0.03 of the PDF estimates. These are graphical sensitivities. They assume comparable scales within each pair and cannot establish the precision of the underlying recordings.

**A check on one common multiplier.** At ±2 pixels the first two ranges do not overlap. At ±3 pixels a multiplier of 0.48 fits all four [ranges](common.csv). This post hoc check concerns only uniform scaling of the printed amplitudes. A single change in effective light can have different effects across conditions. The differing ratios do not isolate tissue loss or rule out optical explanations.

## What survives the missing eye keys

Of 11 index eyes, one was lost before day 28. The ten remaining eyes are from ten animals. Seven were recorded clear from day 5 and three were blurred but imageable then, clearing by day 14. Day-28 OCT reported foveal atrophy in **3 of 7** and **2 of 3**, respectively. Removing case 12 leaves **1 of 2** in the second group. The four eyes with a small scar but no reported foveal atrophy are distinct from the five atrophy outcomes. These counts describe this selected sample only.

The [case table](https://pmc.ncbi.nlm.nih.gov/articles/PMC8314642/#Tab1) also links cases 8 and 14 to opposite eyes of one animal. The generic figure caption calls the comparison eye naive. We exclude case 8 from the following counts because that description is uncertain. Its row in panel A is unknown.

**Even discarding the case 12 link**, at least one eye must have both day-28 atrophy and a dark-adapted 0.01 trace less than 80% of its fellow eye's height. In panel B, four of five have atrophy and two of five (B4 and B5) meet that illustrative threshold even at ±4 pixels. The sets overlap in at least 4 + 2 − 5 = 1 eye. This argument requires the same five case eyes, comparable paired scales and the stated grouping. It gives no named eye.

| Overlap among nine index eyes, ±2 pixels, ratio below 0.8 | Using the explicit B5 key | Without that key |
|---|---:|---:|
| Foveal atrophy and low dark-adapted 0.01 | 1–5 | 1–5 |
| Also blurred on day 5 | 1–2 | 0–2 |
| Atrophy and low ratios in all four conditions | 1–3 | 0–3 |
| Also blurred on day 5 | 1–2 | 0–2 |

Omitting case 12 altogether removes even the first positive lower limit. The ratios quantify a graph feature at an illustrative cutoff. They do not substitute for the authors' qualitative assessment or define an abnormal recording.

## What to take to an archive

Retain case and side keys, dates, separate vitreous and lens observations, graded inflammation, baseline measurements, and both eyes' absolute ERGs. The case shows exactly what can be lost by recording clarity as an inflammation grade. A biological explanation needs independent information about those components.

See the [source and calculation guide](METHOD.md), [exploratory plan](PLAN.md), [eye-level derivative](eyes.csv), [waveform readings](readings.csv) and [assignment bounds](limits.csv). From this folder with Python 3.11+ and the standard library, run `python -B animal.py` and `python -B test_animal.py`. The checks require no downloads.

Based on [Liu et al., Stem Cell Research & Therapy (2021)](https://doi.org/10.1186/s13287-021-02395-6), © the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We classified selected supplementary entries, digitized printed traces and computed conditional bounds. Source figures and publications remain with the authors and publisher.
