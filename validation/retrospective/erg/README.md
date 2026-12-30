# Does the same recording adjustment work on two responses?

**Retain flicker alongside the flash ERG, and count complete follow-ups before restricting analysis to eyes with OCT.** In 32 paired Melbourne recordings, a separate scale factor per cohort could erase the flash peak difference or the flicker difference when fitted separately. Even one scale per person could not erase both differences together within the tested limits. Requiring two OCT measurements also changed the estimated flash contrast from +1.17 to +2.20 µV.

This is a retrospective method check in Parkinson’s disease (PD) and controls, using the same control series as the [earlier single-group analysis](../../next/limits/intraday/Methods.md). It tests how a measurement explanation can fail. Neither response is assumed physiologically stable. The calculation cannot determine the cause of a change, establish a medication effect or verify recovery in uveitis.

## Who contributed?

[Tran et al., Fig. 1 and Methods](https://doi.org/10.3233/JPD-230293) used one eye per participant, chosen by acuity with random selection on ties. Both measurements took place **within visit 2**. The PD measurements bracketed a scheduled midday medication dose. Controls were retested after approximately two hours. Exact elapsed times per participant are unavailable here. The authors used a skin electrode, ten minutes of light adaptation, an 85 Td·s flash and 28.3 Hz flicker. The pupil-tracked protocol and OCT quality rule do not establish the actual flash level, accepted sweeps or mark quality in an individual recording.

The revised [Melbourne workbook](https://doi.org/10.26188/24138420.v2) has 21 controls and 16 participants with PD. We matched cohort, study code and tested side, removing spaces from codes. Each retained person contributes one equally weighted eye within cohort. The two measurements form one change per person. The contrast is the PD mean change minus the control mean change. Write a for positive trough depth, b for the positive b amplitude and P = b−a for the signed flash peak if b uses the same trough.

| Inclusion rule | Control | PD | Contrast in ΔP, µV |
|---|---:|---:|---:|
| All paired ERGs | 17 | 15 | +1.17 |
| An OCT key exists, even with an incomplete second exam | 13 | 10 | Between +4 and +5 |
| Paired ERGs and complete OCT at both times | 13 | 9 | +2.20 |

The middle row deliberately demonstrates an invalid completeness check. One linked OCT record lacks all nine follow-up measurements. Its key survives an ordinary join. The broad interval avoids publishing a precise difference attributable to one individual. The workbook has 15 and 11 OCT records in total, of which 15 and 10 have both measurements. Complete imaging selects 22 of the 32 ERG pairs. The selection shift does not establish bias direction in other archives. We did not score thickness as injury.

| Paired records | Δa contrast, µV | Δb contrast, µV | ΔP contrast, µV | Δflicker contrast, µV | ΔP contrast after omitting one person, µV |
|---|---:|---:|---:|---:|---:|
| ERG only | +0.62 | +1.79 | +1.17 | −2.59 | −0.44 to +2.03 |
| ERG and two complete OCTs | +0.30 | +2.50 | +2.20 | −2.31 | +1.28 to +2.89 |

Deletion ranges round outward. They describe sensitivity to membership, without sampling probabilities. For a and b the squared equal-variance two-sample t statistics on the 32 changes are 0.266952 and 0.424694. These reproduce the two reported group-by-time F(1,30) statistics of 0.27 and 0.42 after rounding. This is consistent with the published denominator. The paper mentions outlier screening, and the release lacks trace-level acceptance flags or a complete explanation for the five roster entries without paired ERGs.

## A second response challenges the first fit

For the 32 paired ERGs, the [Peak calculator](../../next/limits/threshold/README.md) uses control as R and PD as V. It fixes the first reciprocal gain to one and allows the second h between 1/G and G. The first four numeric columns give minimum absolute errors per response and date needed to erase a difference, considering each response separately. The flash calculation cancels common trough shifts. We apply the same scalar criterion to the flicker amplitude F. These columns use the reported values directly.

| G | P, one h | P, h by cohort | F, one h | F, h by cohort | Residual for P−F with rounding, µV | Lowest residual after omitting one person, µV |
|---:|---:|---:|---:|---:|---:|---:|
| 1.00 | 0.292 | 0.292 | 0.648 | 0.648 | ≥3.160 | ≥1.597 |
| 1.05 | 0.212 | 0 | 0.559 | 0 | ≥2.606 | ≥1.044 |
| 1.10 | 0.135 | 0 | 0.474 | 0 | ≥2.083 | ≥0.520 |
| 1.15 | 0.062 | 0 | 0.393 | 0 | ≥1.585 | ≥0.020 |

The final two columns ask a different question. Can **one h per person shared across the two responses** make both adjusted cohort changes agree? If so, their difference Q = P−F must also have zero adjusted contrast. The reported lower bounds allow a separate ±0.05 µV rounding interval around every displayed a, b and flicker measurement, at both times. They include no additional readout error. The small final margin of 0.020 µV illustrates how conditional this conclusion is. Biological variation, unequal gain across stimuli, additional mark error or different retained trials could change the result. These bounds address the observed sample, without testing a population effect.

If b were already measured from the pre-flash reference, use Q = b−F and a ±0.10 µV interval on Q. At G = 1.10 the residual still exceeds 2.776 µV in the 32-person set. For the 22 complete pairs the corresponding lower bounds are 2.781 µV using P−F and 3.261 µV using b−F. The workbook does not document a shared trough reference for each trace. The gain ceilings are hypothetical.

## Recheck

For cohort sign s equal to +1 in PD and −1 in controls, the least possible contribution of one person before division by cohort size is

```
min over h in {1/G, G} of h(s Q₁ − d) − s Q₀ − d.
```

Here d is 0.15 µV for P−F or 0.10 for b−F. The minimum occurs at an endpoint because the expression is linear in h. Add the two cohort means of these contributions. A positive sum excludes simultaneous agreement. A zero or negative lower bound would leave that question open.

Run `python -B -S audit.py` to check [aggregate arithmetic](aggregates.json) without external files. Each arm records sums for a, b, P, F in tenths of a µV at each time, sums of squared a and b changes in those units, and sums of 20 × |s Q₁−d| for both choices of Q. Deletion summaries are rounded outward or down and require the original workbook to reproduce.

For source verification, separately obtain the [revised workbook](https://ndownloader.figshare.com/files/43121452) and [earlier workbook](https://ndownloader.figshare.com/files/42348729). Run `python -B -S audit.py --book revised.xlsx --old original.xlsx --node` here. The [reader](audit.py) checks source hashes and uses demographic ID and side only. The earlier control roster covers 19 rather than 21 entries and misses one ERG participant. The two versions agree in their ERG and OCT cells. In each ERG sheet D, F, H and J, L, N are the first and second amplitudes. Conversion to tenths differs from the stored numbers by at most 6 × 10⁻¹⁵ µV. All signed a entries are negative, b and flicker are positive and a precedes b. With Node installed the optional [calculator replay](calculator.cjs) checks four gain-sharing modes at four ceilings in both analysis sets, using anonymous rows in memory only. It verifies the peak thresholds and positive adjusted a and b for the chosen examples. It does not impose a trough allowance.

[Scope fixed before the two-group calculations](Plan.md). The joint contrast calculation and the incomplete-key diagnostic are exploratory follow-ups. Aggregate values adapt Katie Tran and colleagues’ [2023 University of Melbourne dataset](https://doi.org/10.26188/24138420.v2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), through key matching, sign and precision normalization, cohort selection, aggregation and sensitivity calculations. No original files or participant rows are included.

[A separate VKH check](VKH.md) compares graphs and supplementary tables in a human uveitis series. Keep patient examples separate from accepted eye pairs. Confirm the same flicker export definition at each time point.
