# Did clearer views reveal existing detachments?

**At least one of six additional detachment records came from an eye whose retina could not be assessed at baseline.** That is direct evidence of missing baseline information. It leaves the earlier state of that eye unknown.

Christine Schinagl’s [LMU Munich veterinary thesis, 2017](https://edoc.ub.uni-muenchen.de/22115/) covers 654 eyes of 549 horses with recurrent uveitis. The [later publication](https://doi.org/10.21836/PEM20210301) describes the same cohort. The disease often involved infection and the interval included surgery. This is an adjacent example of how observation changes affect interpretation. Keep its counts separate from noninfectious experimental uveitis.

## What can be recovered

* [Figure 4.31, printed p. 71](https://edoc.ub.uni-muenchen.de/22115/1/Schinagl_Christine.pdf#page=85) gives 14 detachments before surgery and 20 afterward. At baseline, 63 retinas could not be assessed because of media opacity or a small pupil. Folds have their own category.
* [Page 122](https://edoc.ub.uni-muenchen.de/22115/1/Schinagl_Christine.pdf#page=136) says all 14 remained among the 20. It places one additional detachment during surgery and three during the remaining admission. Two histories lack detail.
* [Pages 56–58](https://edoc.ub.uni-muenchen.de/22115/1/Schinagl_Christine.pdf#page=70) describe preoperative folds in the intraoperative case and one of the three inpatient cases. Another inpatient case was unreadable before surgery because of media opacity. We leave the remaining inpatient eye’s baseline status open.

## Sensitivity among the six additional records

Assume a readable baseline classification was accurate and that the fold and detachment categories were exclusive. Count only cases where the detachment could already have existed in an unreadable eye. The four scenarios vary the assumptions about the same six records.

| Evidence or assumption used | Baseline unreadable | Detachment could have been hidden |
|---|---:|---:|
| Only the counts and persistence of the original 14 | 0–6 | 0–6 |
| Add the documented folds and unreadable eye | 1–4 | **0–4** |
| Also assume the third inpatient eye was readable | 1–3 | 0–3 |
| Instead accept all four reported event times as true onset | 1–4 | **0–2** |

Each interval is attainable under its assumptions. The last row depends on trusting a timing judgment even when baseline was obscured. No row establishes how many detachments were actually present earlier.

**Denominator check.** The postoperative bars in Figure 4.31 sum to 654. The text on p. 122 reports 652 assessable by ophthalmoscopy or ultrasound, consistent with 632 without detachment in [Figure 4.75](https://edoc.ub.uni-muenchen.de/22115/1/Schinagl_Christine.pdf#page=137) plus 20 with detachment. Using the text, between 61 and 63 of the 63 initially unassessable eyes became assessable. Different modalities can contribute. We cannot reconstruct a complete transition table or a masked same-field comparison. The two missing histories concern timing and cannot be identified with the two unassessable eyes.

**Bristol implication.** For each apparent new lesion retain the earlier field’s readability, the earliest date seen and any independent evidence of onset. Restrict a claim of incident damage to previously readable, lesion-negative fields with comparable follow-up. Keep other newly detected lesions in a separate count. [Q2](../../PLAN.md) still needs paired independent masked judgments.

Run `python -B -S check.py` to enumerate [the possibilities](check.py). Add `--pdf PATH` to verify the original file and use `python -B check.py --pdf PATH --inspect` with pypdf to check the printed page text. The source PDF was checked on 30 December 2026 UTC and is omitted.

The admission window in this thesis (1997–2015, p. 48) overlaps [earlier LMU observations](../../next/vet/README.md). We do not sum records across those cohorts.
