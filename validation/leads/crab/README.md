# When does a positive average mean both readers saw a finding?

**Ask for the two original scores before counting agreement.** In the 2022 rat example the [prior result](../../crab/README.md) places 3–6 positive structural *averages* in right eyes with clinical grade below 2 at day 14. Requiring both readers to score structure above zero permits **0–4** such eyes under a whole-grade model. Even the existence of one jointly positive low-grade eye then depends on additional information.

## What the sources resolve

* [Crabtree et al. 2022](https://doi.org/10.1371/journal.pone.0270972), [author response to reviewer 1, 17 May, statistical question](https://journals.plos.org/plosone/article/peerReview?id=10.1371/journal.pone.0270972). The authors confirm that Figure 1 uses rat averages. Their answer addresses clinical scores. The histology section specifies right eyes and [Figure 3](https://doi.org/10.1371/journal.pone.0270972.g003) uses individual eyes averaged across two masked readers. The general statistics paragraph also mentions bilateral histology averages.
* The [related application, US20240316219A1](https://patents.google.com/patent/US20240316219A1/en), descriptions of Figures 3D–E and the day-14 results, likewise describes a right eye per rat and two readers. The 4, 5 and 5 eye counts and study description overlap. Treat this as corroborating wording, with no additional cohort or row key. Withdraw right-eye conclusions if the bilateral histology sentence applies.
* [Gilger, Dryad, 2 August 2022](https://datadryad.org/dataset/doi:10.5061/dryad.q83bk3jkq) lists `AAVEqIL10_OE_database.xlsx`, `EQIL-10_Histopath_Database.xlsx` and `README_file.txt`. Downloads require login. Headers, side codes and individual reader columns remain unverified. A targeted search on 28 December 2026 for these filenames, the dataset title, NC State theses and linked public deposits found no verified alternate key. The publication reports terminal histology. No earlier structural record, visibility comparison or serial electrical measurement was established.

## 2022 sensitivity to the scoring rule

Hold the published averages fixed. Assume each is the arithmetic mean of **two final structural grades**, with no rounding. The earlier paper below uses a final structural scale from 0 to 5. Both papers cite [Dick et al. 1994, Table I](https://doi.org/10.1038/eye.1994.10). The 2022 files must establish whether this scale, the increments and the order of grading and averaging actually apply. The alternative rows are stress tests.

| Assumed reader grades and maximum absolute reader gap | Both positive among 14 | Both positive and right clinical grade <2 among 14 |
|---|---:|---:|
| Whole 0–5, unrestricted gap | 1–4 | 0–4 |
| Whole 0–5, gap ≤2 | 4 | 1–4 |
| Whole 0–5, gap ≤3 | 2–4 | 0–4 |
| Half steps 0–5, unrestricted gap | 1–6 | 0–6 |
| Whole 0–6, unrestricted gap | 0–4 | 0–4 |

With whole grades, each of the two 0.5 averages requires a 0 and a 1. A mean of 3 requires both positive if neither score exceeds 5. In the four-eye stratum, the two means of 1.5 and one of 2 can each conceal a zero. **Those three pairs of reader grades are the first records to check** once the scoring rule is confirmed. If all three pairs are positive on both readings, at least one of the four must coincide with a clinical grade below 2. If even one can include a zero, that coincidence is no longer forced without a side link. This test concerns agreement on positivity, not equality of grades.

The calculation retains every compatible within-stratum match. If h eyes have both readers positive and l have low clinical scores among n, their intersection ranges from max(0, h+l−n) to min(h,l). The [day-14 assumptions](../../crab/README.md) use standard errors of bilateral rat means. The table agrees at ±2 and ±4 pixels. For the gap ≤2 row, merely requiring nonzero spread at ±2 still forces one. Means alone permit zero. No probabilities are assigned to reader pairs or possible eye labels.

## A real paired component table from a different study

The 2022 authors cite [Crabtree et al. 2019](https://doi.org/10.1038/s41598-019-56462-3) in their response to reviewer 2. [Supplementary Table 1, pp. 2–3](https://pmc-oa-opendata.s3.amazonaws.com/PMC6934797.1/41598_2019_56462_MOESM1_ESM.pdf#page=2) places vitreous infiltration and four structural component averages on the **same 14 rows**. The paper reports both eyes of seven selected rats at day 14, including two healthy eyes. Figure 3 describes points per eye. The table has no side or fellow-eye key and repeats one healthy label. Counts below use table rows. The two studies never share identifiers here.

* Five rows have a positive structural sum. Of ten rows with mean vitreous component <2, **one** has a positive sum. Of nine with vitreous ≤1, **none** does. This illustrative split uses a histology component, a different scale from the 2022 clinical grade.
* The single qualifying row has mean vitreous 1.5. With whole grades, both readers cannot have recorded vitreous <2. Half steps permit this. Its only nonzero structural component, rod outer segments, averages 1. Whole scores could be 1 and 1 or 0 and 2. The cited rubric includes infiltration at 1 and partial loss at 2. A mean of 1 cannot establish that both readers saw loss.
* The same row, label 4 HLA-G, has nine displayed infiltrative components summing to **6.5** on page 2 and a printed cumulative value of **6** on page 3. Both fall in the same grade. Its structural total agrees. Of 12 labels unique on both pages, this is the only sum discrepancy. The two healthy rows were excluded from that label check only.

This is a joint terminal observation and a check on interpretation. It cannot establish a change, an incidence rate, gradability, or function. A direct longitudinal test still needs linked animal, side and visit identifiers and separately recorded inflammation and structural observations at both times.

## Reproduce

From this directory run `python -B -S readers.py`. The standard-library check uses [the original pixel model](../../crab/crab.py) and enumerates compatible reader splits. For the earlier study, it uses the frequency of each five-component combination, preserving co-occurrence within a row. It uses no other fields to assign identities.

Optionally run `python -B readers.py --pdf PATH` with the linked 2019 supplement and `pypdf` installed to verify the archived digest, paired component frequencies, repeated label and cumulative discrepancies against the PDF text. Numerical summaries adapted from Crabtree et al. 2019 and 2022 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The sensitivity calculations and grading scenarios are secondary analyses.
