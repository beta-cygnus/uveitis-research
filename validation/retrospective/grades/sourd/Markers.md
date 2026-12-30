# Which reference did the plots use for the b-wave?

**The plots support a shared trough.** All 24 paired-wave panels in [Figures S3 and S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/mmc1.pdf#page=7) show two horizontal guides. In each, compare their positions with predictions from the displayed summary amplitudes and the printed y-axis. We did this after seeing the numerical result, as a check of its most consequential measurement assumption.

| Prediction | Maximum discrepancy | Minimum discrepancy of competing interpretation |
|---|---:|---:|
| Lower guide at signed a | 1.34 pixels | — |
| Upper guide at b + signed a | 1.62 pixels | 11.59 pixels for b alone |

That large separation helps distinguish the display conventions. The guides are in the same instrument report as the numbers. This is an internal consistency check. It cannot confirm whether the operator chose the appropriate waveform landmarks, accepted these traces or used the same preprocessing throughout.

## How much evidence is there in the graphs alone?

Read the upper guide relative to zero in animal 2 at DA10. Allow its row and both tick rows to move independently by the stated amount at each date. Compare week 10 against baseline. Entries are in µV, rounded to the nearest tenth.

| Source | Right eye | Left eye |
|---|---:|---:|
| Printed summary, b + signed a | +22 | +14 |
| Numbered rows with rounding | +8 to +34 | +6 to +24 |
| Guide only, nominal | +23.0 | +16.6 |
| Guide only, ±1 px | +13.1 to +33.0 | +6.6 to +26.6 |
| Guide only, ±2 px | +3.1 to +43.0 | −3.3 to +36.5 |
| Guide only, ±4 px | −16.8 to +62.9 | −23.2 to +56.4 |

The left-eye sign depends on access to the table at the two-pixel tolerance. The plotted guides and numeric rows are two readings of the same material. Never pool them as independent observations.

## Reproduce

Run `python -B -S markers.py` on [stored guide coordinates](guides.csv). For an independent extraction use `python -B markers.py --pdf mmc1.pdf` with pypdf, NumPy and Pillow. The [reader](markers.py) checks the file and original RGB image digests on PDF pages 7 and 9. It uses native row coordinates from zero at the top left. In each fixed panel window, find the longest continuous dark vertical segment on the most populated axis column. Between 28 and 259 columns to the right, group consecutive rows with over 67 neutral, nonwhite pixels into two lines and take their midpoints. Voltage at row y is the top label minus the full label span times (y − top row)/(bottom row − top row). The extrema occur at corners of the three reading intervals. See [source attribution](Methods.md) and [repeat check](Check.md).
