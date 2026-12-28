# How we chose one reading of the Auckland plots

**The selected reading is conditional.** The input is a published graph. Some traces disappear behind others. A separate reading of the group plots constrains the weekly totals but cannot assign grades to mice. Neither reading verifies the original animal records, eye sides, visibility or grader agreement.

Source © 2023 Shome, Mugisho, Niederer and Rupenthal, [Biomedicines 11, article 2022](https://doi.org/10.3390/biomedicines11072022), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We digitized Appendix A and Figures 5–7 of the [PMC article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC10377264.1/PMC10377264.1.pdf), SHA-256 `26dcae53dc57b56bf518ca31ace6df0c25bef464d2770c019f505e824ac3b95d`. The supplement contained a reporting checklist. The paths, annotations and arithmetic checks are our own derivatives. No source images are included.

## From visible marks to whole paths

The OCT reading came first. We added the fundus panel as an exploratory extension. The first readings were recorded before reconciliation with the separately digitized group summaries. These checks all concern the same six mice and the same publication.

| Panel | Component | Broad readings | Ordered readings | Matching group plots alone | Nominated reading |
|---|---|---:|---:|---|---:|
| A3a | Vitreous, OCT | 1 | 1 | 1 | 1 |
| A3b | Retinal layers, OCT | 16 | 4 | 10 and 13 | 10 |
| A2d | Structural damage, fundus | 8 | 4 | 4 | 4 |

Read one whole trajectory per mouse from [paths.csv](paths.csv). Each path is a sequence of bilateral integer grades 0–8, numbered in lexicographic order within mouse and panel. Across 234 mouse-week-component entries including baseline, 78 were anchored manually to the two foreground curves, 57 constrained by marker centres, 50 by adjacent segments and 40 by path continuity. **Nine retained multiple values.** The alternatives involve M3, M4 and M6 in A3b and M3 and M5 in A2d. They cannot be combined independently week by week.

**Source discrepancy.** The A2d caption describes no response in M6 for six weeks. The red traces and partial star imply scores 1 and 2 at weeks 5 and 6. We retained the graphical reading and [tested sensitivity to these visits](../joint/README.md). **Correction, 28 December 2026.** The [A3c caption](https://www.mdpi.com/2227-9059/11/7/2022#app1-biomedicines-11-02022) identifies a total over all six components, including the four fundus scores. Our earlier description of this panel as combining just the OCT components was incorrect. The six-component total provides an additional arithmetic and mouse-label check. It is calculated from the same observations. This correction does not change the three component paths used by the model.

## Reading the flags

Each row of [readings.csv](readings.csv) lists path numbers for M1 through M6. The reading index restarts per panel. A flag of 1 means compatible with that check.

* `source_order` requires all six paths to have `ordered=1`. The broad reading permits arbitrary overlap along supported segments. The narrower reading assumes M1 is drawn in front of M2, and so on, and uses the A3b week-2 red star fragment under the green triangle at grade 2.
* `second_edges` checks a separate reading of markers and connecting segments. `second_tips` also uses partly exposed symbols. This still leaves M4 at A3b week 9 at 7 or 8 and M5 at A2d week 7 at 2 or 3.
* `moments` requires all tested weekly sums and sums of squares to match the group plots. A3b readings 10 and 13 exchange grades 0 and 2 between M4 and M6 at week 2. They have identical weekly summaries.
* `nominated` requires **source order, second tips and moments**. One combination passes. The broader analysis retains uncertainty. Of 1 × 16 × 8 = 128 combinations, 96 permit the reported structural maximum of 3 per eye and exactly six eyes at 3 in week 12 (§3.1.4). This separate restriction excludes A2d readings 5 and 6.

## What the offline replay checks

Run `python -B check_paths.py` in this folder with Python 3.10+. It starts from [observations.csv](observations.csv), rebuilds both tables in memory and checks every entry. It also checks the terminal restriction and the reported concurrent rise counts over weeks 1–12. This replay starts after pixel measurement. It cannot detect a wrong legend assignment or missing mark in the input annotations.

* In `centres`, `2G` means a green centre at grade 2. In `outgoing`, `23G` means a green segment from 2 to 3 the following week. R, B, G, K, P denote red, blue, green, black and purple. M1 circles and M2 squares were read manually. Red outside M1 identifies M6. The A2d horizontal black baseline does not identify an animal. The second reading's `edge_sets` and `tip_sets` list allowed grades in M1–M6 order, separated by spaces. A vertical bar joins alternatives.
* The first pass used embedded JPEGs on PDF pages 23–24. Relative to the upper left, A3a and A3b start at x = 169.8 and 1084.3, advance 46.10 pixels per week and use y = 495.10 − 46.07 × grade. A2d starts at 1060.4, advances 43.75 and uses y = 1100.66 − 43.75 × grade. We checked median colour in a 3 × 3 centre and continuous ink within three pixels at 121 points along the interior 17–83% of each proposed segment, using central hue votes. No monotonicity constraint was applied.
* The `b_*` and `c_marker_y` fields give vertical pixel positions in Figures 5–7, pages 15–17. B supplies the plotted centre and spread. C tests percentage change in a weekly total relative to its first reference week, week 3 for Figure 5 and week 2 for Figures 6 and 7. This formula is assumed. Figure 6c mentions onset in week 1, where the plotted mean appears zero. The script tests all nonzero reference totals. Missing lower caps at Figure 5b weeks 3 and 4 use the upper half only.
* We tested whole-grade rounding of the B centre, either direction at half steps, and SD with divisor 6 at ±1.5 pixels. This gives one moment pair per tested week across 32 weeks of group plots. At ±3 pixels nine squared totals become ambiguous, yet **the same complete paths pass**. Using divisor 5 at ±1.5 pixels leaves 18 weekly checks incompatible and no complete reading passes. The paper reports SD without specifying the divisor. These limits depend on the plotting convention and are not confidence intervals.
