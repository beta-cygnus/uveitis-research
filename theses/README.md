# A second rendering of the same six mice

**What changed.** Avik Shome’s [University of Auckland doctoral thesis](https://hdl.handle.net/2292/68877) (2023), [appendix figures 2 and 3](https://researchspace.auckland.ac.nz/server/api/core/bitstreams/67884525-0490-47d2-b781-d8477899590a/content#page=142), printed pp. 129–130, preserves separate drawing objects where plotted markers overlap. All **234** focal marker values agree with the nominated readings of [Shome et al. (2023)](https://doi.org/10.3390/biomedicines11072022), including the baseline. Among the [candidate readings](../source/readings.csv), only these three match their respective panels.

| Plotted endpoint | Panel | Matching reading | Candidates |
|---|---|---:|---:|
| Fundus structural damage | A2d | 4 | 8 |
| OCT vitreous | A3a | 1 | 1 |
| OCT retinal layer | A3b | 10 | 16 |

**Interpretation.** Use these trajectories for questions about the plotted grades. The other readings remain useful to stress transcription uncertainty. This check resolves which values are drawn in the thesis, including M4 weeks 7–8 (vitreous 6 to 1, structural 3 to 4, retinal layer 5 to 7). The chart is a second representation of the same reported series. It cannot verify the underlying records, restore sides, quantify visibility or establish an independent replication. Individual eyes were graded and combined. A change in a recorded grade does not date a tissue injury.

**Internal check.** The thesis also shows the optic disc, retinal vessels and retinal tissue separately (A2a–c), plus a summed response (A3c). Adding the six components reproduces the plotted total for **78 of 78** mouse-weeks. These checks share the same source. Two caption discrepancies warrant retaining the original chart readings explicitly. A2d shows M6 at 1 and 2 in weeks 5 and 6 despite a description of no early response. A3c places M5 at 44 in week 12 although the caption puts M1–M5 in the range 40–43. The component sum also gives 44. The printed total axis ends at 45 and the theoretical scale at 48.

## Replay without network access

From the project root, run `python -B theses/vectors.py`. This standard-library check compares all candidates in [the article reconstruction](../source/README.md) with the three saved thesis fingerprints. It does **not** re-read the PDF. Use `--source PATH` to supply another location for the source directory.

For a direct check, obtain the [unmodified public PDF](https://researchspace.auckland.ac.nz/server/api/core/bitstreams/67884525-0490-47d2-b781-d8477899590a/content) and run `python -B theses/vectors.py --pdf PATH` with pypdf available (tested with 6.21.4). This checks the file digest, all seven series fingerprints and every component sum. No PDF, original figure or eye-level file is distributed here. The thesis remains under its author’s copyright. The article readings are project derivatives under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The parser is specific to this document. It uses the first and last axis ticks in each local chart, marker stroke colour and shape, legend order M1–M6 and offsets to marker centres. For each of the 546 markers the horizontal position was within 0.007 week of a tick and the vertical position within 0.007 grade point (components) or 0.025 point (total) of the nearest integer. This measures drawing precision only. The [fingerprints](checks.csv) are SHA-256 of 78 unsigned bytes per chart, mice 1 through 6 in order, weeks 0 through 12 within mouse. Column `sum` is a numerical checksum.

## Targeted search, 28 December 2026 UTC

The [Auckland catalogue record](https://researchspace.auckland.ac.nz/server/api/core/items/af81c664-265f-4839-a93f-fca7fe385842) and [original file listing](https://researchspace.auckland.ac.nz/server/api/core/bundles/d730581f-f67e-45b8-818a-1812d9c6d57f/bitstreams) identified a single thesis PDF. Appendix figure 4 offers illustrative paired views, without a longitudinal series of separate eye grades. The later group plots and regression table do not supply this key.

* A targeted Harvard DASH and university-index search for Maryam Shayan with uveitis, grading, ERG and dissertation did not locate an openly indexed side-linked table for the [2026 study](https://doi.org/10.1016/j.exer.2026.111312).
* A text screen of [Kaufmann, Munich](https://edoc.ub.uni-muenchen.de/17668/1/Kaufmann_Ulrike.pdf#page=91) and [Pallas, Glasgow](https://theses.gla.ac.uk/6807/7/2015PallasPhD.pdf#page=148) for individual eyes, clinical scores, retinal damage and appendices in EAU sections identified no usable longitudinal side-by-component key. A text screen can miss unindexed figures. These searches cannot establish absence of original records.
