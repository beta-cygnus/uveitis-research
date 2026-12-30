# Two uveitis examples disagree across displays

**Check the eye key and the averaging rule before fitting a recording explanation.** Two published Vogt–Koyanagi–Harada (VKH) examples contain absolute a and b amplitudes at four time points. In three of eight comparisons, the difference between their b amplitudes falls outside the corresponding graph even after allowing every marker and axis endpoint four pixels of movement. A scale test on the supplementary values also finds a conflict across dark and light responses. These are findings about two example panels. Eye identity through time remains unverified.

## What was recovered

[Souto et al., 2026](https://doi.org/10.1007/s10633-025-10080-9) followed 42 eyes of 21 people. The article treats month 1 as the first standardized assessment after initial treatment. The methods describe dark and light adaptation, a RETI-port system, ERG-jet electrodes and averages of eight stimulus responses. Patients with inadequate dilation or media opacities were excluded. Eyes were classified by the month-48 recording. This retrospective grouping and the selected illustrations preclude an independent prediction test.

| Source | Data available |
|---|---|
| [Tables 1 and 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13083520/#Tab2) | Clinical and electrophysiological summaries by final classification. Medians and ranges cannot identify a paired change. |
| [Supplement 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13083520.1/10633_2025_10080_MOESM1_ESM.docx) | One embedded figure with two representative patient panels. Each contains traces and a numerical table for months 1, 6, 12 and 48. |
| [Supplement 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC13083520.1/10633_2025_10080_MOESM2_ESM.docx) | One table of statistical comparisons. No roster or individual signal values. |
| [Figure 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC13083520.1/10633_2025_10080_Fig3_HTML.jpg) | Month-48 images and a graph of maximal scotopic and photopic b amplitudes for the two examples. |

We compare the subnormal example (B) minus the normal example (A), matching panels by the authors’ labels. The display does not specify side at each time, whether both eyes contributed, or whether both displays use the same accepted traces. Image orientation cannot supply this missing key. A difference could reflect side selection, averaging or transcription. It cannot establish which display, if either, is incorrect. The [earlier São Paulo analyses](../../../human-link/README.md) may overlap this cohort.

## Display check

Take the difference between the two printed b values at each time, allowing ±0.05 µV per entry for rounding. In Figure 3C, let y be the pixel row of the normal marker minus that of the subnormal marker, increasing down the page. The upper and lower grid lines are 119 pixels apart. The spans S are 600 µV for maximal scotopic responses and 300 µV for photopic responses. At tolerance e per coordinate the graph permits

```
S × (y + u) / (119 + v),    |u| ≤ 2e,    |v| ≤ 2e.
```

Allow the grid to vary separately for each time point. This favors agreement. The table gives the remaining distance between the two intervals, rounded down.

| Incompatible b gap at ±4 pixels | Minimum separation, µV |
|---|---:|
| Month 6 photopic | 2.13 |
| Month 12 maximal scotopic | 14.37 |
| Month 48 maximal scotopic | 3.76 |

At three pixels four intervals are separated. At five pixels only the month-12 dark comparison remains, by at least 3.20 µV. At six pixels none is separated by this test. The tolerances are sensitivity choices. Neither a common calibration across months nor the accuracy of each individual marker is certified when the intervals overlap.

## A conditional dark and light check

Use **Supplement 1 alone**. Select the maximal scotopic and photopic a and b rows. The separate rod b row does not have a matched a here. Assume that a is measured as positive trough depth and b as the rise from that same trough. Any shared trough offset cancels in P = b−a. The table reports differences between the two examples, in µV.

| Contrast B minus A | Month 1 | Month 6 | Month 12 | Month 48 |
|---|---:|---:|---:|---:|
| Dark P | −220.9 | −67.6 | +39.0 | +63.7 |
| Light P | −168.0 | −37.8 | −27.7 | −102.3 |

Can a positive scale factor per panel at month 12, shared by its dark and light responses, make the two panels have equal changes from month 6 in both signals? **No, under the stated assumptions.** Fix month-6 gain to one. Consider Z = dark P − 1.5 × light P. The coefficient was chosen after inspecting the data to give a simple sign check.

* At month 6 the difference Z(B)−Z(A) is −67.6 + 1.5 × 37.8 = −10.9 µV.
* At month 12, applying the formula within each supplementary table gives Z(A) below −30 and Z(B) above +30 µV. Any positive multipliers h leave h(B)Z(B)−h(A)Z(A) positive.
* Allowing ±0.05 µV per measured a and b can move Z by at most 0.25 µV per panel. The month-6 target remains at most −10.4 µV and the month-12 signs persist.

The argument requires neither stable individual amplitudes nor a numerical gain ceiling. It asks only for agreement in the **between-panel changes**. Different scaling across response types, additional peak or baseline errors, a b amplitude already referenced to baseline, or changing eye membership would require a different analysis. The panel conflict cannot establish retinal damage, a treatment effect, trace acceptance or a biological explanation. The article supplies no linked series of masked visibility and structural grades for these example traces.

## Reproduce

Run `python -B -S vkh.py` to check the [stored contrasts and two sign flags](vkh.json). The [checker](vkh.py) uses exact fractions. The optional `--supplement FILE.docx` verifies the original file and embedded PNG hashes. It does not read the printed numbers automatically.

For an independent reread, open Supplement 1 and transcribe the four specified amplitude rows for each panel into a private file with the header `panel,month,dark_a,dark_b,light_a,light_b`. Use eight lines covering A and B at months 1, 6, 12 and 48. Run `python -B -S vkh.py --table private.csv` locally to check the contrasts and signs. Keep that file private.

With Pillow installed, `python -B vkh.py --figure Figure3.jpg` verifies the original 708 × 728 JPEG and measures the grid and markers in the native image. On rows 555–683 using zero-based coordinates, locate seven grid bands by median channel brightness below 243 across each plot. At marker columns 95, 167, 240, 313 and 436, 509, 582, 655 measure the two darker bands using mean brightness below 218 across seven columns. Band midpoints determine the separations. The sign test uses only the printed numerical tables.

Contrasts and pixel measurements adapt [Souto et al.](https://doi.org/10.1007/s10633-025-10080-9) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No subject rows, scans or source images are redistributed.
