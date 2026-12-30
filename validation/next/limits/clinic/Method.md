# What a gain explanation would require

[Question and findings](README.md) · [Exploratory scope](Scope.md) · [Reproducible code](ou.py)

## Source and limits

[Ou, Copland, Theodoropoulou et al. (2020)](https://doi.org/10.1111/jcmm.15016), Journal of Cellular and Molecular Medicine 24, 3958–3970, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted original Figure 1A–B vector marker centers and tick locations to voltages and calculated new sensitivities on those means. The derived tables are shared under the same license. Decimal places support verification only.

Use [the NIH PDF, p. 5, printed p. 3962](https://pmc-oa-opendata.s3.amazonaws.com/PMC7171318.1/PMC7171318.1.pdf#page=5) and [article text](https://pmc-oa-opendata.s3.amazonaws.com/PMC7171318.1/PMC7171318.1.xml). Section 2.10 describes the Micron IV system and a range of focal stimuli. We use the common 2.7 label on the two plots and do not convert between linear and log energy. The time ticks are day 0, 45, 90, 120, 150 and 180 even though the axis also describes intensity. The article reports longitudinal assessment, but the publication does not identify an eye roster, identical averaging weights, a shared trough definition or recording quality per date. Figure 1 caption mentions three experiments and SD. These calculations do not use SD or infer experimental units. The [supplemental figures](https://pmc-oa-opendata.s3.amazonaws.com/PMC7171318.1/JCMM-24-3958-s001.pdf) and [legends](https://pmc-oa-opendata.s3.amazonaws.com/PMC7171318.1/JCMM-24-3958-s002.docx) do not supply an eye or acquisition key. The data statement directs inquiries to the corresponding author. No request was sent.

## Measurement

The [smaller image](https://pmc-oa-opendata.s3.amazonaws.com/PMC7171318.1/JCMM-24-3958-g001.jpg) obscures the two starting a markers. The PDF retains their separate paths. Read red circles as controls and blue squares as diabetic (DM). Use the midpoint of the two distinct vertical coordinates of the circle’s four Bézier endpoints, or the midpoint of the square's top and bottom. For a use the origin and top horizontal tick centers. For b use the centers of the lowest and highest tick rectangles. PDF ordinates increase upwards. If the axis labels are zero and ±H, the magnitude is H times (y − zero) / (top − zero).

[Coordinates](coords.csv) are in PDF points. The [sensitivity grid](changes.csv) allows each marker and each tick ordinate to move by up to the stated number of points. Every mark on the same panel uses the same axis. At fixed inverse gains, choose marker extremes according to their coefficients. Tick extremes suffice because the denominator is positive and the expression is fractional-linear in either tick. The panels have independent scales. These are sensitivities to reading choices. They do not reflect the sampling error, display calibration or between-animal variability.

## Two waves and one recording scale

Use C for control, D for DM, g for gain relative to the chosen reference and h = 1/g. At each follow-up, allow a signed net shift u to influence both positive distances a and b. Undo a shift and gain by replacing a measured endpoint Y with (Y − u)/g. The reference levels are left on their original scale. Then P = b − a eliminates u. Equal corrected changes in P require

```
hD PD1 − hC PC1 = PD0 − PC0
```

The final plotted P values stay positive under the tested coordinate ranges. This makes opposite gain corners sufficient to find the extreme P contrast if gains can differ. For one common gain, evaluate its two ends. A continuous expression on the connected range of gains and chart coordinates covers every value between its extrema. The script brackets the smallest reciprocal ceiling permitting zero to 6 decimals. “None” in the G columns means opposite signs across dates for every reading make a positive common gain impossible.

At nominal coordinates the P equation cuts a line segment out of the inverse-gain square. To fit both waves at once, write

```
M = hD bD1 − hC bC1 − (bD0 − bC0) = hD uD − hC uC
```

Require |u| ≤ U and u ≤ L in each group, with L the smaller of its two final wave magnitudes. This prevents negative corrected amplitudes. The least possible U at fixed gains is the largest of |M|/(hC+hD), (M − hD LD)/hC and (−M − hC LC)/hD. Each branch is fractional-linear along the segment. Evaluate the two segment ends and its intersections with M = 0, M = (hC+hD) LD and M = −(hC+hD) LC. The script verifies both corrected equalities, gain bounds and nonnegative outputs using exact fractions. The five day-zero fits can be realized together by holding the reference error at zero and varying later offsets independently. [Joint table](joint.csv) gives constructive fits, rounded. “None” here means no fit at that cap.

## A test across the two dates

This additional test was motivated by the observed change of sign. Use the same day-0 reference for both dates. Let s = PC0 − PD0 and ρ = gD/gC. The peak equation implies ρ = (PD1 + gD s)/PC1. With nonnegative s even after the tested errors, any fit at both dates must satisfy

```
ρ45 / ρ180 ≥ [(PD45_low + s/G) PC180_low] /
                [PC45_high (PD180_high + G s)]
```

Take the smaller bound at the ends of the **same** s interval, since the right-hand side is fractional-linear in s. For an extra error E on each group's recorded peak per date, expand each final peak interval by E and the s interval by 2E. The script checks positivity. Using separate intervals for each date relaxes the requirement of common chart ticks. This yields a conservative necessary bound, with no claim that it is attainable. [Ratio table](ratio.csv) excludes a stable ratio only where the lower bound exceeds one. Under the selected day-zero fits at G = 1.20 the nominal ratio across dates is about 1.729. The group-specific multipliers are modeled effective recording differences. Hardware calibration by itself does not measure all of them.

## Reproduction

Run `python -B -S ou.py` in this folder for an offline check. Optional `--pdf PATH` verifies the original file digest, inflates only the matching page content stream and reproduces the chart coordinates from paths. No downloads or PDF libraries are required. Use `--write` only for regeneration.
