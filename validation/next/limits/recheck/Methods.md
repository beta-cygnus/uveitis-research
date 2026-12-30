# Replaying the control comparison

[Results](Control.md) · [Original scope](Plan.md) · [Extension](Extension.md)

## Source and unit

[Vats et al., Communications Biology (2025)](https://doi.org/10.1038/s42003-025-08242-1) provide [Supplementary Data 21](https://pmc-oa-opendata.s3.amazonaws.com/PMC12106806.1/42003_2025_8242_MOESM23_ESM.xlsx). We inspected the second sheet, `Figure 1E-G&Figure S1`. Baseline columns B–Q contain 16 entries. Control follow-up R–AE has 14, with AF and AG empty in these rows. The other group has 16 at follow-up in R–AG. These are unlabeled numerical positions. An eight-animal figure legend cannot identify bilateral pairs by itself. The [reporting summary, p. 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12106806.1/42003_2025_8242_MOESM24_ESM.pdf#page=2) does not identify the reason for the zero columns. No trace-level quality flags were found in the analyzed blocks.

| Data | First control rows | Other group rows | Endpoint comparison rows |
|---|---:|---:|---:|
| Dark a | 3–9 | 32–38 | 64–70 |
| Dark b | 13–19 | 43–49 | 74–80 |
| Light b | 23–27 | 54–58 | 84–88 |

Within each endpoint comparison row, columns B and C are zero and D–Q match the control follow-up values R–AE from the first blocks in order. All other-group endpoint cells match in R–AG. This holds for all 19 rows. It is a duplicate-value test only. The calculations use the seven dark strengths. Photopic entries check the pattern independently of the choice of dark strengths. The first worksheet arrangement and the added zeros are scenarios. Neither establishes how the values were obtained.

[Column data](columns.csv) retain the source block, date, local spreadsheet column and dark amplitudes. The same column label in different blocks does not identify the same observation. Values round to 0.001 µV after verifying discrepancies below 10⁻¹⁰ µV. [Control changes](changes.csv) subtract means over all 120 size-14 subsets from the 14 follow-up mean. The smallest and largest changes also follow by removing the two lowest and two highest baseline values respectively. For b−a, compute the difference per slot first. Data adaptation, coordinate readings, selections, rearrangements and calculations by this project under the source's [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) terms. Neither full workbook nor any original figure is included.

## Can the public displays represent the same averages?

Read y downward from zero on the [main paper](https://pmc-oa-opendata.s3.amazonaws.com/PMC12106806.1/PMC12106806.1.pdf#page=3), PDF p. 3, 2,000 × 2,402 image Im2, and [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12106806.1/42003_2025_8242_MOESM1_ESM.pdf#page=1), p. 1, 1,247 × 1,340 image Image21. Use the control endpoint magenta squares in 1e and 1f and dark magenta triangles in S1d and S1e. For overlapping markers, estimate center from the matching error-bar caps. The seven x positions are approximately (657,700,743,786,829,872,893), (1147,1190,1234,1277,1320,1363,1384), (154,196,238,280,322,364,385), and (564,606,648,690,732,774,794) respectively. [The code](display.py) lists the y coordinates and ticks. For S1d use the regular 0 and 80 ticks. The topmost short line is displaced from the regular tick spacing.

For a marker y between top t and zero z with top value H, use H(z−y)/(z−t). Allow each tick and marker to move by ±p pixels, checking all eight corners per mark independently. These outer ranges relax the shared-axis constraint. The most conservative disagreement tests therefore survive enforcing one axis per panel. A successful per-marker fit may use different axes. Reading allowances express no sampling uncertainty.

With p=4, the 16-slot means lie inside all seven individual ranges in 1e, S1d and S1e but none in 1f. Using 14 positive columns lies inside five in 1f. [Every coordinate check](display.csv). To ask whether a common gain could reconcile the endpoint means across strengths, remove any shared trough movement using P = b−a. At p=6 the printed main P divided by the 14-slot P gives **0.878–1.095** at 0.1 and **1.163–1.479** at 30 cd·s/m², rounded outward. The ratio ranges do not intersect. When including both zeros, both ratio intervals multiply by 16/14 and remain separate. This conclusion assumes the same strengths, sign and weights for each wave. It cannot identify which source to prefer or why different displays disagree.

## Best possible cross-date assignment

Suppose that the selected entries in a slot form a coherent response across the selected intensities within a date. For a pair of slots write x and y for baseline and follow-up response at a given strength. The ideal relation is later = g × earlier for a single pair-specific g in [1/G, G]. Allow ±E µV around each date’s reading independently. This is feasible precisely when

```
|y − g x| ≤ E (1 + g)
```

For b−a the common trough cancels if the same observed trough contributes to both magnitudes. E then describes error of the *peak relative to the pre-flash reference*, with signed values allowed. For b alone E applies directly to the b magnitude. These models are separate.

Set t=1/(1+g). Intersect t in [1/(1+G),G/(1+G)] with every interval [(x−E)/(x+y),(x+E)/(x+y)]. The denominator is positive in all extracted pairs, including those with small negative y. Requiring each lower endpoint to be no greater than each upper endpoint yields the exact minimum E per pair. Search the resulting finite costs for the lowest threshold enabling 14 distinct pairings. [Assignment output](assignment.csv) gives one feasible assignment of baseline column labels in follow-up R through AE order. This is a mathematical construction only.

For example, for P across 1, 10 and 30 at G=1.10, below **119939/2100 µV** five endpoint columns R, X, Z, AA, AC can connect only to four possible starts J, K, M, Q. This rules out a complete assignment. Equality admits one. A [second checker](confirm.py) tests these witnesses and obstructions directly in g without the t transformation. At G=1.10 it also enumerates every one of 16,384 subsets of the follow-up columns in each primary margin check. The largest excess of a subset's size over its distinct possible starting columns is the minimum unmatched count. Outputs depend on a fixed roster across the tested strengths. They are not evidence of 14 identified eyes.

## Run locally

From this directory use Python 3.10+ and the standard library.

```
python -B -S screen.py
python -B -S ratings.py
python -B -S control.py
python -B -S display.py
python -B -S assignment.py
python -B -S confirm.py
```

Optionally use `control.py --book PATH` with Supplementary Data 21 and `ratings.py --book PATH` with [Wang’s supporting values](https://pmc-oa-opendata.s3.amazonaws.com/PMC11981632.1/jciinsight-10-184072-s117.xlsx). Both verify a pinned file digest. The first also checks all 19 duplicate comparisons. The saved [query receipts](receipts.csv) distinguish service errors and HTTP responses with non-data content. No command shown contacts a remote service.
