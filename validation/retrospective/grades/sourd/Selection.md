# What changes when we require local OCT coverage?

**The animal-weighted mean DA10 b change switches from −2.25 to +1.75 µV.** Neither sign is stable across the repeated readings. The point of this example is the choice of records behind that sentence. No clinical significance is attached to the size of the difference.

[Open the offline review](../../../../Review.html) and switch from **All ERGs** to **Both local fields**. This retrospective, exploratory calculation uses [the same four eyes](README.md) at baseline and week 10. Each eye must have both named local OCT strips shown on both dates to enter the restricted subset. Central OCT alone retains all four. Requiring both local strips sets aside animal 2's left eye, which lacks the initial region 3 strip. Its baseline absence is a gap in the display. We do not infer that the image was lost, obscured or never taken.

Take mean change in each animal's eligible eyes. Average the two animal means. Across the four eyes in order 1R, 1L, 2R, 2L the initial weights are ¼ each. The restricted weights are ¼, ¼, ½, 0. The displayed DA10 b changes are +91, +22, −53 and −69 µV. All records are unchanged.

| Signal | All eyes, µV | Both local fields, µV |
|---|---:|---:|
| DA3 b | +4.50 [−13.50, +22.25] | +12.00 [−3.50, +26.75] |
| DA3 P | +35.75 [+24.65, +45.90] | +34.65 [+26.03, +41.58] |
| DA10 b | −2.25 [−16.75, +12.75] | +1.75 [−13.50, +16.75] |
| DA10 P | +41.75 [+33.25, +50.75] | +43.75 [+33.75, +53.25] |
| LA3 b | −3.43 [−8.80, +1.75] | −13.65 [−18.83, −8.68] |
| LA3 P | −0.50 [−5.68, +4.48] | −9.83 [−14.58, −5.35] |

The first number comes from printed summaries. Brackets allow all numbered choices, half the last printed unit of rounding and independent repeat choices in each eye. They do not quantify biological variability. The LA3 b change appears consistently negative after restricting the images, whereas the full set allows either sign. The phenotypes of the two animals differ. Neither mean estimates a population effect. The records cannot say how an independently masked field review would have changed the result.

Run `python -B -S ../../tool/replay.py` here. Add `--node` to verify all nine selections using the same calculation as the worksheet. [Sources](Methods.md) · [Panel coverage](coverage.csv) · [Measurement reference](Markers.md)
