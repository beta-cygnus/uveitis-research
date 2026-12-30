# Could moving the a mark absorb the inferred offset?

**Only a narrow conditional exclusion.** This retrospective example uses the largest absolute fitted u among right dark recordings with matching codes. In [Chen et al., p. 30](https://pmc-oa-opendata.s3.amazonaws.com/PMC12279882.1/Data_Sheet_1.pdf#page=30) and [p. 33](https://pmc-oa-opendata.s3.amazonaws.com/PMC12279882.1/Data_Sheet_1.pdf#page=33) the code ends in 5. A separate date on the subject line changes. These pages meet the alphanumeric rule only. See [source review](Methods.md).

| Right eye, dark 3.0 | A, µV | B, µV | D, µV | a time, ms | b time, ms |
|---|---:|---:|---:|---:|---:|
| Page 30 | 25.4 | 45.2 | 19.8 | 25 | 70 |
| Page 33 | 14.1 | 76.3 | 62.2 | 15 | 43 |

Under unchanged underlying peaks with the baseline and positive peak marks fixed, g = 62.2/19.8 = 3.1414 and u = 14.1 − 25.4g ≈ −65.69 µV. Let δ add to both printed distances when choosing a different a mark. Then A₁ + δ₁ = g(A₀ + δ₀), so **δ₁ − gδ₀ ≈ 65.69 µV**. At least one |δ| must reach 65.69/(1+g) ≈ 15.86 µV. Allowing ±0.05 µV on every printed amplitude lowers that requirement to about 15.764 µV. Earlier A low, B high and later A high, B low achieve the minimum.

## What the displayed lines allow

Use a ±4 ms neighborhood around each marked trough, consistent with the earlier minipig sensitivity example. For the specific crops below, a 20 ms grid cell spans roughly 65 pixels and a 100 µV cell about 94. Assume at most 3.5 pixels/ms and at least 88 pixels per 100 µV. Use ±2 pixels of center uncertainty. A horizontal radius of 17 pixels covers the entire time window.

Starting at (173,301) and (100,337), origin at the top left, keep all 8-connected grayscale pixels darker than the cutoff inside the 35-column window. Search rows from 50 above to 35 below the marked center. At cutoffs 80, 100, 120, 140, 160 and 180 of 255, this component spans all columns. It includes the marker crossbars, giving the alternative mark more freedom than the trace alone. In the relevant directions the first mark can move up to row 290 and the second down to 348. Both excursions are at most 11 pixels before the center allowance.

Thus neither date can provide more than **(11+2) × 100/88 = 14.773 µV** in its favorable direction. The required 15.764 exceeds that cap. At ±3 pixels vertically the same bound widens to 15.91 µV and becomes inconclusive. This is a check on two displayed traces, separate from a reader study. Processing, peak choice, reference drift, a wider window or a different subject linkage would change the question. The 27 ms shift in the b mark itself warrants checking before treating the two waveforms as vertically scaled copies.

## Reproduce on the original PDF

Use Poppler pdftoppm (tested 26.11.0). Its scans generated font warnings. Check the actual crops if a renderer differs. To reproduce both grayscale windows in the current directory run

```
pdftoppm -gray -scale-to 2200 -f 30 -l 30 -x 172 -y 790 -W 640 -H 617 Data_Sheet_1.pdf window
pdftoppm -gray -scale-to 2200 -f 33 -l 33 -x 172 -y 790 -W 640 -H 617 Data_Sheet_1.pdf window
python -B -S trough.py --crops .
```

Without `--crops`, [the checker](trough.py) uses the six stored pairs of vertical limits per page. Data adapted from Chen et al. (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
