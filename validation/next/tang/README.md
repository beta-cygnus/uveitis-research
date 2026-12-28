# How often would a 20% fall flag a repeat reading?

**A one-week rat repeatability check.** A drop of at least 20% in the recorded dark-adapted b-wave magnitude flags **4–6 of 25** left eyes in Figure 2j. Even if each reading could differ by 10% from a common underlying amplitude, **13–15 of 25** pairs would still be incompatible with that simple explanation, in either direction. These are conditional readings of one plot. The study cannot separate technical variation from biological change. These counts are neither false-positive rates nor calibration for inflamed eyes, different ERG systems or other species.

[Tang, Abbott, Allen and Luu (2025)](https://doi.org/10.1007/s10633-025-10045-y) report 25 normally sighted Brown Norway rats, each contributing the same left eye at two sessions one week apart. The other eye belonged to a different study. The four panels reuse these animals. A single amplitude per endpoint and session gives no intensity-response curve. There are no linked inflammation, damage, field visibility or individual signal-quality scores here.

## Read the change markers first

Each cell gives the lower and upper counts across ±3 pixels in the vertical coordinate, treated as separate ranges per marker. All denominators are 25. The two right columns ask different questions.

| Figure 2 | Endpoint | Magnitude down ≥20% | Unchanged magnitude incompatible at ±10% per reading |
|---|---|---:|---:|
| i | DA10 a | 3–4 | 10–12 |
| j | DA10 b | 4–6 | 13–15 |
| k | PhNR-B | 6–7 | 12–13 |
| l | PhNR-P | 7–8 | 16–18 |

The methods divide the signed difference by session 1. For a change of `p` percent, `r = 1 + p/100` is the second-to-first magnitude ratio. PhNR-B is negative throughout the reported range, so taking magnitudes preserves this ratio. PhNR-P uses a different reference. DA10 and PhNR are separate conditions. The fall threshold is inclusive at `r ≤ 0.8`. A reading model `measured = common magnitude × (1 + error)` with absolute relative error at most `e` in each session is feasible exactly when `(1-e)/(1+e) ≤ r ≤ (1+e)/(1-e)`. Count an incompatible pair as certain only if its entire ratio interval misses that range. A partial overlap contributes only to the upper count. These thresholds are illustrative.

The script also reports center, ±2 and ±5 pixel results and 5% and 20% error scenarios. At ±5 pixels, DA10 b still has 4–6 falls, with 10–16 pairs incompatible at ±10% per reading. The 3-pixel allowance combines 2 pixels for marker placement and 1 for the axes. This is sensitivity analysis, without a statistical coverage claim.

**Why measure the dots?** The central 80% intervals in the Results have upper limits of 40.8%, 58.1%, 47.6% and 52.9%. The blue upper guides labeled 90% appear near 25%, 39%, 33% and 53% respectively using the axis ticks (rows about 216, 843, 1452, 2058). The discrepancy in the first three panels remains unresolved. Neither guides nor textual percentiles determine these counts. The horizontal axis is a cumulative position, never an animal key.

## Can both amplitudes be read?

- [pairs.csv](pairs.csv) gives positive **magnitudes in µV**, x for session 1 and y for session 2. A point links two sessions within its panel. The rule resolves 24 centers in b and 25 in c. **One b-wave pair is unresolved.** No invented duplicate, inferred identity or matching between waves is supplied. Treat close centers as conditional on the separation rule. Even a visibly isolated mark could conceal another. The 24 b-wave centers average 631.0 and 646.3 µV, against the reported all-eye means 621.3 and 638.8. The 25 PhNR-B centers average 39.57 and 37.32 µV (published magnitudes 39.6 and 37.4).
- [agreement.csv](agreement.csv) records centers separately in f and g. Each nominal scatter point maps to a distinct compatible mean/difference marker within 2 pixels on both axes, including the sign reversal when converting PhNR-B magnitudes back to negative values. This is a check against another view of the **same measurements**. It neither verifies multiplicities nor supplies independent replication.
- [ranks.csv](ranks.csv) gives all plotted `r` values and bounds. As a direction check, use ±3 pixels separately for each scatter axis and ±3 for each rank. Maximum one-to-one agreement permits all 24 b and all 25 PhNR-B scatter centers to correspond to distinct ranks. Reversing the sign, changing the denominator to session 2, or doing both allows at most 20 in either wave. Assignments are discarded. Near cutoffs the center estimates can disagree. For example b yields 6/24 nominal falls from scattered pairs versus 5/25 from ranked dots. Prefer ranks for change counts.

## Reproduce

Run `python -B -S markers.py` from this directory with Python 3.12. It checks the tables, threshold arithmetic and cross-plot matching. Add `--pdf PATH` for direct extraction from the exact [open NIH-hosted PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12436515.1/PMC12436515.1.pdf), verified by digest. Only `--pdf PATH --write` regenerates the three CSVs. The script never downloads anything.

Coordinates are zero-based from the upper left of the embedded 1869 × 2412 raster. The manually identified tick anchors are in [markers.py](markers.py). In i–l, each rank's y is the midrange of dark pixels within five columns of its tick-derived position. In b, c, f and g the script scores dark disks, keeps centers at least four pixels apart and orders them by x then y. In pairs the padding for each axis is 3 pixels, 4 near the identity line or 5 for a neighbor within eight pixels. The bounds quantify coordinate shifts conditional on marker detection. Extra decimal places preserve arithmetic, far beyond chart resolution. `mark` is local to each file **and** wave, `rank` is local to its wave. Neither permits a join. `s1`, `s2` and `r` are center readings, with `_lo` and `_hi` bounds rounded outward.

**Credit and version.** CSVs adapt Figure 2, page 138, from Xiuying Tang, Carla J. Abbott, Penelope J. Allen and Chi D. Luu, [Inter-session repeatability of electroretinography and visual evoked potentials of the Celeris system](https://link.springer.com/article/10.1007/s10633-025-10045-y), *Documenta Ophthalmologica* 151, 133–143 (2025), © The Author(s) 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include digitization, absolute magnitudes, ratios and uncertainty ranges. The [publisher](https://link.springer.com/article/10.1007/s10633-025-10045-y#change-history) records publication on 10 August and addition of a supplement on 23 August 2025. [PMC12436515](https://pmc.ncbi.nlm.nih.gov/articles/PMC12436515/) archive version 1 contains that [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12436515.1/10633_2025_10045_MOESM1_ESM.docx), a comparison table of repeatability statistics. Underlying data are by request. These derived coordinates do not replace the original records.
