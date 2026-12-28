# Source and reconstruction

The two CSV files contain project readings of the published appendix plots of **Shome, Mugisho, Niederer and Rupenthal (2023)**, [Biomedicines 11, 2022](https://doi.org/10.3390/biomedicines11072022), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transcribed plotted totals, retained alternatives where marks overlapped, and checked these against group summaries. The CSV files are modified derivatives, not the authors’ native measurements. [Appendix figures](https://pmc-oa-opendata.s3.amazonaws.com/PMC10377264.1/PMC10377264.1.pdf#page=23).

* [paths.csv](paths.csv) gives one possible whole trajectory per panel, mouse and path number. Weeks 1–12 provide the analysis window. Week 0 is excluded. A3a is vitreous OCT grade, A2d is fundus structural grade, A3b is retinal layer grade on OCT. Each total represents two eyes, each graded 0 to 4.
* [readings.csv](readings.csv) gives combinations of six paths in mouse order M1 to M6. A nominated combination is consistent with the additional published summaries. The broader readings encode uncertainty in the plots. No probability is assigned to them. The structural cap of 3 and six final grade-3 eyes follow §3.1.4 and further restrict feasible combinations.

[How the plot readings were selected](PROVENANCE.md) gives the ambiguous positions, additional assumptions and the effect of alternative interpretations. The [offline replay](check_paths.py) reproduces the candidate readings from 39 panel-week summaries.

**28 December source check.** An [independent reading of the thesis curves](../theses/README.md) confirms the nominated paths and resolves the overlapping markers. [A separate arithmetic check](../validation/Vector.md) selects the same one of 128 combinations. A3c is the total of all six components. This corrects our earlier description of that panel and leaves the component findings below unchanged.

## One forced interval

M4 weeks 7 to 8 has vitreous total 6 then 1. Both eyes must begin at 2 or above and end at 1 or below. A simultaneous structural change from 3 to 4 requires exactly one eye to increase, since integer changes in two eyes add to one. That eye’s vitreous score necessarily fell. Its identity remains unknown. If changes of at least two are required in both components, the example is no longer forced.

The OCT retinal layer total also rose from 5 to 7. The eye with the OCT rise could differ from the one with the fundus rise. Neither score measures retinal function. Weekly visibility, animal-specific ERG and onset of tissue injury cannot be read from these plots.

Across six mice, 23 of 66 intervals have a declining vitreous total. The nominated reading has 7 simultaneous structural rises among these 23 and 18 among the other 43. The target is a counterexample to a deterministic rule. These numbers supply no evidence of increased risk after a decline. The 66 intervals share six mice.

[Chen et al., Figure 3](https://doi.org/10.1371/journal.pone.0063904.g003) shows why a clearer view is a competing interpretation. [Bradley et al., Table 1](https://doi.org/10.3389/fimmu.2021.630022) includes a grade of 5 for a retina that cannot be seen. Always check how a particular archive encoded lost visibility.
