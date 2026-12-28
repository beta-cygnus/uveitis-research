# Audit of the eye dots

This is a post hoc extension. After the [initial means analysis](PLAN.md), the public figure files became available for direct inspection. The week 12 source discrepancy was apparent before measuring the dots. The procedures and stress values below are descriptive checks on this particular print.

## What the dots show

The [marker file](marks.csv) contains positions in source pixels measured from the upper left. Each row is a plotted mark with **no identity across outcomes or visits**. We count exactly ten distinct disks in each bar shown below. We assume that each disk is one eye as described and that the sets of eyes are unchanged. Ten dots support the nominal count but cannot prove complete follow-up or rule out substitutions.

| Series | Week | Fundus grade counts from 0 through 4 | Graph mean | Text mean | Dark-adapted b-wave below baseline |
|---|---:|---|---:|---:|---:|
| Reg-2.3 | 8 | 0, 3, 4, 3, 0 | 2.0 | 2.0 | 9 |
| Reg-2.3 | 10 | 0, 1, 3, 3, 3 | 2.8 | 2.9 | 10 |
| Reg-2.3 | 12 | 0, 0, 4, 1, 5 | 3.1 | 3.5 | 8–9 |
| Vit D-15 | 8 | 5, 5, 0, 0, 0 | 0.5 | 0.5 | 4–6 |
| Vit D-15 | 10 | 4, 5, 1, 0, 0 | 0.7 | 0.7 | 3–4 |
| Vit D-15 | 12 | 4, 4, 0, 1, 1 | 1.1 | 1.1 | 5–6 |

The red line markers agree with the Reg-2.3 fundus means from the dots to plotting precision, including 2.8 and 3.1. The separate OCT score curve gives approximately 2.5, 3.1 and 3.1, consistent with the text. The OCT score panel does not give eye dots. No thickness change is used as a substitute.

With the main ±2 pixel allowance, the Reg-2.3 series has 7–9 eyes and 4–5 mouse averages below baseline at all three displayed visits. With ±3 pixels these limits widen to 5–9 eyes and 2–5 mouse averages. The two-endpoint eye range stays 7–9. For Vit D-15 the ±2 pixel eye limits are 0–6 below baseline at both endpoints and 0–4 at all three visits. A falling fundus grade alongside below-baseline ERG at both endpoints is compatible with 0–4 eyes in that series. These are within-series counts only.

## Bound construction

* For each DA b-wave dot, positive downward distance from the zero line means a negative change from baseline. A dot and the zero line can each move by r pixels. Distance strictly greater than 2r guarantees a loss, distance greater than −2r permits one. The [table](panel_bounds.csv) includes r = 1, 2 and 3. The main value r = 2 is a stress smaller than the roughly five-pixel marker radius. It does not estimate biological error.
* For five mice, consider all 945 unordered ways to group ten eye markers into pairs at each visit and average within pair. Use the smallest and largest support counts over every possible partition. Combine visit counts by set intersection as in [METHOD.md](METHOD.md). No pairings are selected or exported.
* For a grade rise, match sorted week 8 grades against sorted week 12 grades. The maximum count is obtained by giving each earliest unmatched low grade the smallest later value that beats it. Any larger qualifying value can be exchanged for that choice without reducing the number of matches. Subtract the maximum number of non-rises from n for the minimum. Reverse the visits for declines. Repeat across the possible bilateral partitions. In Reg-2.3 only a 3 to 2 can be a strict decline at the eye level, so at most three eyes qualify. Five week 12 eyes scored 4 against a week 8 maximum of 3. At least two of those five must be among the seven or more with ERG deficits at both visits.
* A `ties` suffix allows an equal tick value to hide a strict change in either direction. Distinct grade levels, including distinct half-point averages, stay ordered. This does not correct grading errors. In rows using the written means, minimum increases are bounded by dividing the smallest net score gain by the largest per-unit change of 4 and rounding up. `plot` and `text` refer to alternative fundus sources. OCT score bounds always use the text. `low` with multiple weeks requires all those visits. Each row is evaluated separately. These enclosures can be conservative because extra cross-panel constraints and exact error bars are unused.

## Image checks

The disk search is confined to the bars in Figures 2B and 4B. It takes local minima of mean red intensity capped at 138 over a radius of four pixels and retains centers at least eight pixels apart. Intensity cutoffs of 15, 22 and 25 give the same centers. Fundus marks land within two pixels of integer ticks spaced 56.5–62 pixels apart. Optical inspection of zero ticks and full vertical spans in the ERG column gives y = 742.5, 1152 and 1482.5 and scales of 233/500, 248/600 and 248.5/400 pixels per µV. The four endpoint ERG averages recover the printed values to within 1 µV.

The Reg-2.3 week 12 bar caps are near y = 1525 and 1557. Half of the cap span corresponds to 25.75 µV. Moving each cap and each calibration endpoint by up to two pixels gives an upper reading of (32 + 4) × 400 / (2 × (248.5 − 4)) = 29.45 µV. This supports the conditional SEM check in [README.md](README.md). It does not identify the statistical unit from the graph alone. The direct dot analysis uses no error-bar assumption.

To replay the image checks, save the public [Figure 2](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/67654cca2e86/nihms-2223742-f0002.webp), [Figure 3](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/347eed709d79/nihms-2223742-f0003.webp) and [Figure 4](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp) as `fig2.webp`, `fig3.webp` and `fig4.webp` in one local directory. Run `python -B panels.py --figures DIRECTORY` with Pillow (tested with 13.0.0). SHA-256 checks in the script reject other versions. No images are redistributed.
