# Could a clearer view change the number of positive readings?

**In a simulation based on masked readings, changing sensitivity alone can give the wrong direction.** One retinal study lets us check both directions of disagreement against a separate examination. A uveitis study shows why a missing follow-up cannot be counted as a poor view.

## When the same eye has a separate reference examination

[Morrison et al., e-ROP Tables 1, 2 and 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC5156479/#T5) compare masked image readings with an ophthalmologist's assessment of the **same eye at the same session**. Readers graded quality by retinal field and read every set, including poor views. Good and fair counted as acceptable. Among 7,905 submitted sets, 7,819 had an evaluable reference examination for referral-warranted retinopathy of prematurity.

| Acceptable views | Analyzed sets | Negative reading among exam positives | Positive reading among exam negatives | Positive readings at a fixed exam-positive fraction |
|---|---:|---:|---:|---:|
| 0–3 | 725 | 16/48 | 124/677 | 23.35% |
| 4 | 1,118 | 21/64 | 116/1,054 | 16.85% |
| 5 | 5,976 | 126/702 | 938/5,274 | 24.48% |

**The last column is a simulation.** Give every row the pooled reference-positive fraction of 814/7,819. Multiply this fraction by the row's sensitivity and the remainder by its false-positive rate, then add. Moving from four to five acceptable views gives **+7.62 percentage points** in the simulated rate. Of that, +1.55 points come from the change in sensitivity and +6.07 from the change in false-positive rate. Moving from the first row to the second gives **−6.50 points** despite slightly higher sensitivity. Contrasts use unrounded values.

Availability differs from quality. Only 339 sets had exactly four images submitted. At least **779 of the 1,118** analyzed sets with four acceptable views therefore had all five images submitted. The first two rows can mix missing and poor views.

The groups contain different eyes and sessions. This calculation standardizes the fraction positive on exam, leaving severity and other differences uncontrolled. The examination is fallible, the masked image readers also judged quality, and the counts include repeated visits and both eyes. The paper accounts for clustering in its inference. We show descriptive arithmetic only. **Do not use the numerical rates to calibrate uveitis.** A Bristol analysis can ask whether both directions of disagreement change with visibility.

## Which missing views were actually called poor?

In the [FAST uveitis analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC12995472/#fig2), [Figure 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12995472.1/gr2.jpg) gives a sequence of eye counts. The [earlier review](../../../clarity/README.md) covers the measurements among selected eyes.

| Visit | Entering | No Spectralis scan available | Quality or protocol exclusion | Software issue or missing clinical data | Retained |
|---|---:|---:|---:|---:|---:|
| Baseline | 432 | 63 | 72 | 30 | 267 |
| Month 6 | 267 | 44 | 6 | 20 | 197 |
| Month 12 | 197 | 31 | 9 | 14 | 143 |

Of 124 losses after baseline, six were explicitly attributed to poor quality at month 6. Month 12 groups nine quality and protocol exclusions together. Thus **6–15** could be coded as quality losses under those labels. This bounds reported categories only. It cannot explain missing scans or establish how much disease obscured a view.

The graders were masked and used an image quality threshold. Their reported correlation of 0.983 concerns vitreous intensity among selected scans. The [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12995472.1/mmc1.pdf) contains a regression table. Neither supplies the two original quality judgments per field needed to test grader agreement across visits.

One participant count needs clarification. If 432 distinct eyes came from 216 people, all contributed two. Retaining 267 eyes from 147 people leaves 120 people with both eyes retained and 27 with one. Then 96 people contributed at least one excluded eye. The Results report 95. Keep the eye counts separate from any participant reconstruction.

Run `python -B -S detection.py` for [aggregate replay](detection.py). Optionally add `--sources DIRECTORY` for the four source files named in the script. The two article texts are [Morrison et al.](https://pmc-oa-opendata.s3.amazonaws.com/PMC5156479.1/PMC5156479.1.xml) and [Alhelaly et al.](https://pmc-oa-opendata.s3.amazonaws.com/PMC12995472.1/PMC12995472.1.xml). Figure 2 and the supplementary table are verified by fingerprint and were read manually. No individual retinal images were used. Checked 30 December 2026 UTC.
