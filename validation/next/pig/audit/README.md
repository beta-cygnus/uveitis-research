# Are the printed amplitudes consistent with the plotted traces?

**Yes for absolute marker distances. Sign and timing need separate checks.** This retrospective technical audit uses the [published reports](https://doi.org/10.5281/zenodo.15130305) in a minipig study, outside uveitis. The chart and its table derive from one recording. Their agreement cannot establish independent trace acceptance.

## What changes for the right-eye comparison?

Among 12 animals with paired right-eye dark-adapted (DA) reports, two warrant review. The left-eye report alone cannot form a pair.

* B422 baseline OD has a above N at **all six steps**. In step 6 the printed 245.36 µV is compatible with the 12.80 graph units between N and a. The a marker is just 0.16 units below the first visible sample. The large separation arises from the N marker near the beginning of the plot, about 1.5 displayed ms in. This cannot establish the true baseline or the origin of the early excursion. Its b-wave distance is separately compatible with 34.05 µV.
* At step 1, b precedes a in B435 baseline OD (23.0 vs 30.1 ms) and B422 later OS (10.2 vs 21.5 ms). B435 also has a small a–b separation. Neither the time label nor the horizontal position resolves the reversal in favor of a first.
* No clear b-below-a reversal appears. Small N–a separations at display resolution occur in 28/36 DA step-1 rows and 5/36 step-2 rows. The LA single and continuous reports have none of the orientation, small-separation or timing flags. Continuous markers need not share single-flash physiological meanings.

| DA steps retained in both OD reports | Pairs with no clear reversal or timing flag | Also require both signs resolved at every step |
|---|---:|---:|
| 1–6 | 10/12 | 0/12 |
| 2–6 | 11/12 | 9/12 |
| 3–6 | 11/12 | 11/12 |

These are sensitivity subsets, **not** estimates of usable recordings. A global exclusion for a small a-wave could discard the entire full-series b-wave comparison. The evidence favors retaining the printed analysis and identifying the affected series in a separate calculation.

## How the geometry was checked

[Plan](Plan.md). Each PDF row gives 512 polyline vertices. Marker crosses are associated by label and row. The display has positive y downwards. Relative to the first visible sample, `markers.csv` stores x and y offsets of N, a and b in 0.16-unit integer quanta and the largest nearest-vertex error across those markers (maximum coordinate distance). The vertical grid spans 1,141 quanta over 14 DA or 6 LA divisions, each with the report's printed µV scale. Horizontal span is 2,140 quanta over 200 ms. Check a downward from N and b upward from a. Treat separations within two quanta as small and b at or before a as a chronology flag.

All 288 rows in 72 reports match the absolute N–a and a–b distances to less than one quantum (maximal discrepancies 0.1535 and 0.1512 graph units). Each marker lies within one quantum of a trace vertex. Maximal departure from a printed marker time is 0.2256 **graph units**, below two quanta. Neither displayed resolution nor geometry identifies physiological reliability.

## A label conflict in LA step 2

All 24 right-eye labels say 30 Hz. The 12 left-eye labels say 28 Hz. Relative ticks are identical in all 36 plots, spanning 228.64 horizontal units over four intervals (about 30 Hz). [A separate post hoc check](Frequency-plan.md) found smaller one-cycle waveform mismatch for the 30 Hz lag in **36/36**, including 12/12 left-eye reports. Left-eye squared-error ratios (28 Hz lag divided by 30 Hz lag) range from 4.656 to 26.898. The preference persists with all three alternative interval-count and start combinations.

`lags.csv` gives losses in integer units. For a frequency h, advance by 5 × interval count / h samples, interpolating linearly. Sum squared differences over common starts through sample 419, with ordinates multiplied by 420 for exact arithmetic. The check presumes a uniform displayed time base. The actual stimulus frequency cannot be certified from a plotted response or tick marks. Preserve the reported labels and avoid a matched cross-side interpretation.

## Reproduce offline

```text
python -B -S geometry.py
python -B -S geometry.py --raw "path/to/ERG"
```

The first command uses the two derived CSVs and parent `printed.csv` and `reports.csv`. The second also verifies each original PDF hash, re-reads printed cells and geometry directly from this edition's drawing instructions, and compares both derived files. Use the extracted ERG folder of `ERG Kiraly et al.rar`. Supply `--pig` for a different parent table folder. To regenerate missing tables in a fresh folder use `--raw` with `--create` and neither derived file present.

Derived data and calculations from Czech Academy of Sciences, Institute of Animal Physiology and Genetics, [Full-field electroretinography data](https://doi.org/10.5281/zenodo.15130305), 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [associated study](https://doi.org/10.1167/iovs.66.1.48). No original traces or figures included.
