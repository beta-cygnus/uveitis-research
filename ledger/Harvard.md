# A potential ERG source with no listed eye-grade file

**Reclassify this lead as a potential functional measurement check.** In a 28 December 2026 review of the [Harvard dataset](https://doi.org/10.7910/DVN/IZE4OA), seven of 12 registered component filenames referred to electroretinography (ERG). No component was identified as the Figure 6 eye imaging or grading data. The filenames cannot rule out additional columns or unlisted files. No row-level content was accessible.

## What could be checked during the outage

We used the [DataCite parent record](https://api.datacite.org/dois/10.7910/dvn/ize4oa) and followed its 12 `HasPart` DOIs individually through the public metadata API. Each child referred back to the same parent. An initial reverse search by parent text had returned no matching records. The explicit relationship list proved more useful. The [component register](harvard.csv) gives titles, direct metadata links and the project classification. The [Harvard service notice](https://support.dataverse.harvard.edu/status) dated 24 December anticipated gradual restoration during the week of 4 January 2027.

| Paper item indicated by file metadata | Files | Relevance |
|---|---:|---|
| Figure 7 | 7 | Six partial ERG files and one summary. Pre and post labels cannot establish a paired animal, side, recording quality or common waveform. |
| Figures 1, 5 and 8 | 3 | Other measurements in the study. No eye image or grading table identified by name. |
| Tables 2 and 3 | 2 | Cell-based measurements. These are separate from the in vivo clinical grading. |
| Figure 6 | 0 | No specifically labelled file for the ocular images, histology or clinical scores. |

The [paper, Figures 6 and 7](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0227524#pone-0227524-g006) describes masked review, a composite clinical score and averaging per mouse. The accompanying paragraph describes five mice per group at each interval while nearby summaries mention eight. Confirm denominators from the original roster. A per-mouse value is insufficient for a same-eye comparison.

Day-14 terminal histology cannot belong to an eye with a subsequent recording. The Figure 7 caption places follow-up at week 3 and the text places it at week 4. Even a common cohort does not settle the visit date or identify individual eyes.

## Smallest useful follow-up

When files can be accessed through normal channels, check the [summary metadata](https://api.datacite.org/dois/10.7910/dvn/ize4oa/aple6f) and a pre/post pair of **headers** before any bulk analysis. Check animal key, side, dates, units, amplitude type, stimulus, repeat and usable-recording flag. Seek a corresponding nonterminal imaging key only if those fields exist. A file naming a figure, a similar group size or a matching row position cannot supply a key.

If only unlinked responses are present, consider a stimulus-response sensitivity check if waveforms, strengths and recording conditions are comparable. Stop the three-domain analysis unless there are independent inflammation, structural and functional observations in the same eye. This file search adds no observations to the [Auckland](../source/README.md) or [Reg-2.3](../mouse/README.md) analyses.
