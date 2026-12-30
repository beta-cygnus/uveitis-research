# A Bristol example where retaining an earlier ERG would matter

**Keep the day-45 record as well as the day-0 and day-180 records.** In [Ou et al., Figure 1A–B](https://pmc-oa-opendata.s3.amazonaws.com/PMC7171318.1/PMC7171318.1.pdf#page=5), a recording explanation bounded between 1/1.20 and 1.20 needs a different relative scale earlier to fit both dates. That is a specific reason to check acquisition dates, channels and accepted traces before interpreting a whole time course.

This is an adjacent **diabetic retina** study with coauthors from Bristol’s Academic Unit of Ophthalmology, including David Copland, Sofia Theodoropoulou and Andrew Dick. It is a real application to published group means. No original eye identities, trace weights or calibration records were recovered. It does not validate [Shayan](../Contrast.md) or adjudicate the authors’ biological conclusions.

## What the plotted means allow

[Ou et al., §2.10 and Figure 1](https://doi.org/10.1111/jcmm.15016) report focal, scotopic measurements. Both panels show a flash label of 2.7 and the same day labels. Use the magnitude of the negative a-wave and keep the conventional positive b-wave. If a and b share the same voltage reference, trough, traces and weights, their difference P = b − |a| is the positive peak relative to the pre-flash voltage. The shared trough cancels. The article does not establish all those conditions.

| Plotted day | Control P | Diabetic P | Diabetic minus control | Required net offset at G = 1.20 |
|---|---:|---:|---:|---:|
| 0 | 183.7 | 168.6 | −15.0 | Reference |
| 45 | 171.3 | 219.0 | +47.7 | 1.74 |
| 90 | 145.1 | 163.8 | +18.7 | 7.59 |
| 120 | 166.8 | 136.0 | −30.8 | 0 |
| 150 | 161.2 | 114.1 | −47.1 | 0.61 |
| 180 | 102.5 | 69.3 | −33.3 | 6.33 |

All values in µV. The last column gives the minimum allowance **per group** for a shared a and b trough term at that follow-up. A recording multiplier can differ by group and day within [1/1.20, 1.20]. It must be the same for both waves of that group at that date. We test whether the corrected mean changes from day 0 could be equal across groups for both waves. A common true change can be nonzero. The gain ceiling is hypothetical.

* **Last visit alone.** From day 0 to 180 the diabetic-minus-control difference in change is −47.56 µV for b and −18.23 µV for P. The P difference can be erased beginning at G ≈ 1.113 if group gains can differ. The value rises to 2.212 with one common gain. With ±0.50 PDF point in each plotted coordinate, even the P difference itself spans −36.68 to +0.03 µV. Do not claim the final comparison alone is robust.
* **All five follow-ups.** At nominal chart positions the whole sequence can fit when the gains vary and the net offset bound is at least 7.592 µV at G = 1.20. But no single positive gain shared by the groups can reverse the sign of the P difference between day 0 and day 45. Even differing group gains require the **ratio** of diabetic to control gain at day 45 to be at least **1.586 times** that at day 180. A stable relative scale would fail.
* **How fragile is that rejection?** With ±0.50 point chart uncertainty the required ratio across dates is still at least 1.123. Allow an additional independent 2 µV of peak or voltage-reference error per group and date, and the lower bound falls to 1.028. At 3 µV this bound drops below 1 and ceases to exclude a stable ratio. Losing a necessary condition does not establish a fit. These are deliberate stress cases, not measured error rates.
* **Choosing a new reference changes the question.** The text describes weeks 6–25. If day 45 is treated as the undistorted reference, the day-180 P change contrast is −80.93 µV, with G ≈ 1.608 needed for separate gains. This would reset both group reference scales. Use the intended original reference and keep all dates.

[Measurement and proof](Method.md) · [Observed chart means](means.csv) · [Reading sensitivity](changes.csv) · [Fitted examples](joint.csv) · [Ratio bounds](ratio.csv)

## Decision for Bristol

[Bristol’s inflammatory eye disease group](https://www.bristol.ac.uk/clinical-sciences/research/ophthalmology/research/inflammatory-disease/) and [enhanced imaging team](https://www.bristol.ac.uk/clinical-sciences/research/ophthalmology/research/inflammatory-disease/enhanced-imaging-platform/) study local inflammation and retinal damage. The ERG precedent establishes a plausible use, with no evidence of a linked uveitis archive or unmet need. The [Bristol OCT inventory](https://data.bristol.ac.uk/data/dataset/ypfrg4sz8jwi2ehjqjubbq526) and [OCT2Confocal](https://research-information.bris.ac.uk/en/datasets/oct2confocal/) describe imaging resources. Neither catalogue supplies the missing electrical record.

* **Proceed** if a historical cohort has absolute wave pairs, retained trace and eye keys, prespecified dates, signal acceptance decisions and a conclusion that depends on recording stability. First verify that arm timing, channels, electrode and reference records permit the required difference. Similar equipment alone cannot establish a bound. If the waveform conventions or sample weights differ, stop subtraction.
* **Deprioritize** extra public OCT scoring. In the [same 21 Bristol eyes](../fit/README.md), switching which section was reviewed first changed the apparent yield of a second section while the combined result stayed fixed. Retain the original interpretation and the preselected field before proposing a review. Stop if all comparable views were already reconciled.

The three independent [uveitis validation tests](../../../PLAN.md) remain open. No treatment inference, sample-size estimate or proposed animal work follows.
