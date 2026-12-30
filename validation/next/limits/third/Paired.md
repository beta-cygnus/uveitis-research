# Does using both recorded eyes undo the examples?

**The fit survives in every assignment of the control sides.** For each of ten hypothetical mice, we used the recorded right and left a and b measurements from one independent control mouse. We kept the two waves of an eye together. We then tried all 1,024 ways of assigning those paired starts to the two synthetic eye slots, with the same assignment at weeks 8 and 12. The change values are still anonymous chart readings from a different study.

| Four-pixel construction | Assignments with positive measured and corrected a and b at both dates | Smallest amplitude, week 8 | Smallest amplitude, week 12 | Week-8 peaks below baseline |
|---|---:|---:|---:|---:|
| [Signed peaks](fourfit/README.md) | 1,024 / 1,024 | 34.79 µV | 3.10 µV | 2 of 20 |
| Same example with extra grid check | 1,024 / 1,024 | 34.79 µV | 3.18 µV | 2 of 20 |
| [Positive peaks](fourfit/Positive.md) | 1,024 / 1,024 | 34.70 µV | 3.09 µV | 0 of 20 |

The minima include all orientations, both waves and both measurement states. Week 12 has no negative peaks in these examples. The corrected contrasts remain exactly zero by construction. Because both eyes of a mouse have the same multiplier, swapping the starting values cannot change its mean corrected change. It **can** make a magnitude inadmissible or change a peak's sign. That is the point of the side check. The earlier descriptive variation measures apply to their specified profiles. No cap on variation is imposed here.

## How the 120 starting eyes were used

The four +0.3 log cd·s/m² panels are the [60 wild-type control mice](../scales/README.md) from [Liber, Barboni, Aoki, Kremers and Vaillend](https://doi.org/10.12751/g-node.91g71z). Within each workbook the two wave measurements are matched on animal and labeled side. The [script](sides.py) checks the source archive checksum, normalized profiles and paired means before computing differences. These data contain no Shayan eye identifiers. They supply neither a matched flash strength nor a repeat uveitis visit.

[Differences](differences.csv) contains one row per control. Sort the two (a,b) pairs by descending a. For each wave store 100 times half the first minus second amplitude, rounded to the nearest integer. The b difference can be negative. Add and subtract those values divided by 100 from the [bilateral means](../scales/scales.csv) to recover two paired starts. This preserves which b belongs with which a, removes the side name and introduces at most 0.005 µV error per amplitude. The difference columns, reconstructed profiles and derived control summaries are adaptations distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Numerical precision supports replay only.

Run `python -B -S sides.py` here. The default check uses the included rounded differences. It verifies that every amplitude stays clear of zero and that every measured peak stays more than 0.01 µV from zero. Multiplication by a positive gain preserves the peak sign. Add `--archive PATH_TO_ZIP` for the original [Liber archive](https://doi.gin.g-node.org/10.12751/g-node.91g71z/). The table above uses the original decimals. Both versions give the same counts. The [analysis record](SidePlan.md) marks this as a retrospective check.

[What a separate peak error changes](Peak.md) · [Gain history](README.md)
