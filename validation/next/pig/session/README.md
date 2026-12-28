# Could one scale change explain eyes recorded on the same dates?

**All four right eyes recorded on 27 May and 20 July fit individually. No single gain fits all four at a 10% allowance. At 11% one does.** A second pair of dates also shows a conflict between individually feasible profiles. The [reports](../reports.csv) give calendar dates, not proof that the equipment, recording sessions, calibration or operating conditions were shared.

This [post hoc check](Plan.md) asks whether one gain ratio g can apply across animals with the same two dates. Each eye may have its own effective input ratio q between 1/3 and 3, its own nondecreasing a curve and its own single-peaked b curve. As in the [continuous check](../smooth/README.md), both waves within an eye share q and g. Gain is positive with no further cap. Retain the 11 animals with resolved right-eye DA markers at steps 3–6. Use the printed magnitudes, 10% relative error per value and a maximum absolute log slope of 1 as the main sensitivity.

| Earlier and later dates, 2021 | Animals | Fit with individual gains | Most that can fit simultaneously with one gain |
|---|---:|---:|---:|
| 26 May and 19 July | 3 | 2 | 1 |
| 27 May and 20 July | 4 | 4 | 3 |
| 28 May and 20 July | 2 | 2 | 1 |
| 28 May and 21 July | 2 | 1 | 1 |

Nine eyes fit on their own. At most six fit simultaneously if each date pair has one gain. Each right eye contributes once. The four groups share some calendar dates and are not independent replicates. We cannot infer which eye, if any, had a recording problem. The first and last rows already include individually incompatible eyes. Only the two middle rows isolate a change from complete compatibility to failure solely by imposing shared gain.

## A contradiction using order alone

Let c = 11/9, the largest allowed ratio of two measurement errors expressed as multiplicative factors. Use the [printed µV values](../printed.csv).

* **B416.** Earlier b at strength 0.3 exceeds earlier b at 1 even after accounting for error (221.87 > c × 170.31). A single-peaked curve cannot rise beyond 1. The later highest input is 3q ≥ 1. Its magnitude therefore requires g ≥ 215.44/(c × 170.31), about **1.0350**.
* **B433.** If q ≤ 1, later b at nominal strength 1 falls between the earlier inputs 0.3 and 1. A single peak forbids a dip below both earlier responses. Hence g ≤ c × 237.05/min(321.55, 288.36), about **1.0047**. If q ≥ 1, nondecreasing a at strength 0.3 gives the tighter g ≤ c × 52.75/64.61. No choice of q for this eye can bridge the gap.

This contradiction needs no numerical slope limit. The [checker](session.py) verifies that the bounds are sharp at slope 1. For the second conflict, B439 requires at least 1.4496 while B450 allows at most 1.1382, rounded. The [per-eye intervals](gains.csv) preserve disjoint ranges.

## What could change the conclusion?

On the [one-percentage-point grid](dates.csv) from 10% to 20%, the two middle rows first allow a shared gain at 11% and 16%, respectively. At 20%, slope 1, ten eyes fit individually and two of four groups fit completely. At 20% and slope 2 all eleven eyes fit individually, while the three recorded on 26 May and 19 July still cannot share a gain. These are assumed tolerances. Using the [first displayed vertex](../reference/README.md) for a instead of the printed distance preserves both middle-row conflicts at 10% and slope 1.

For an archive review, keep existing session identifiers, calibration records, reference conventions and trace-quality decisions. Test a common-gain explanation only where a shared scale is meaningful. Per-eye gain can also absorb recording or other differences. A conflict cannot identify a particular cause. These surgical-study measurements do not validate an inflammation or injury endpoint.

## Replay

Run `python -B -S session.py` here. The calculation reuses the [adjacent-knot constraints](../smooth/exact.py), projecting onto g instead of q. Write Q = q^(2K) and G = g². For each input order and peak, every constraint has form Q^i G^j ≤ r with i and j each −1, 0 or 1. Pair every upper and lower bound on Q to obtain exact rational intervals of g⁴. Merge touching components within an eye. Count the maximum number of overlapping eyes at any left endpoint. The script checks the 660 earlier individual-feasibility decisions in the opposite projection and reproduces 120 group rows. In gains.csv, part 0 is empty and other parts are closed intervals rounded for display.

Data derived from Czech Academy of Sciences, Institute of Animal Physiology and Genetics, [Full-field electroretinography data](https://doi.org/10.5281/zenodo.15130305), 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [study, selection and limitations](../Source.md).
