# What would one attendance record resolve?

**The named eye has repeated OCT. Its vitreous decline is conditional.** [Ail et al., Figure 3A–C](https://pmc.ncbi.nlm.nih.gov/articles/PMC8844404/#fig3) show NHP39 left-eye OCT at baseline and months 1, 2 and 5. The authors describe outer retinal disruption from month 1 through month 5. This establishes persistence. It does not establish new damage between months 1 and 5.

The [Results](https://pmc-oa-opendata.s3.amazonaws.com/PMC8844404.1/PMC8844404.1.xml) describe four eyes per group, with NHP24 and NHP39 in the high group. Red vitreous grades visible in [Figure 3C](https://pmc-oa-opendata.s3.amazonaws.com/PMC8844404.1/gr3.jpg) are 1 and 3 at month 1, 0.5 and 1 at month 2, and only 0.5 at month 5. If those grades cover the named eye at months 1 and 5, **it must fall**. Either shorter interval can tie. Dot overlap hides counts. The four-eye summary does not independently verify each visit.

| Assumption about visible grades | Possible high eyes graded at both months 1 and 5 | NHP39 left necessarily included? |
|---|---:|---|
| One point per graded eye, ties may overlap, missing grades allowed separately | 0–4 | No |
| Additionally, each exam includes all four grading channels | 2–4 | No |
| All four eyes graded twice | 4 | Yes |

All paired eyes fall. The middle row follows from four distinct anterior grades at month 1 and two at month 5. Even grading every channel in both right eyes at month 5 could leave the left eye out. Each row assumes the displayed values exhaust the grades of measured eyes.

The posterior score includes cells and the view of the fundus. Its visible value of 1 at both endpoints does not establish masked field comparability. The opacity grade could rise, remain unchanged or fall. No linked ERG appears. [Supplement S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC8844404.1/mmc1.pdf#page=5) labels an antibody comparison NHP24 where the article describes NHP21. Serum panels and Table 1 cannot fill the attendance gap. This post-intervention example cannot estimate an effect or replicate the target disease trajectory.

**Smallest useful check** — confirmation that NHP39 left contributed a vitreous grade at both visits. Run `python -B -S check.py` for the [assignment bounds](check.py), or `python -B check.py --image gr3.jpg` with Pillow to verify the visible red grade positions. No original figure is reproduced. Checked 30 December 2026 UTC.

**Additional file check.** The [article PDF, p. 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC8844404.1/PMC8844404.1.pdf#page=4) and [combined version, p. 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC8844404.1/mmc2.pdf#page=4) each render Figure 3 as a single 1,340 × 1,295 image. There are no separate vector marker paths on that page or embedded attachments in either document. The [BioStudies record](https://www.ebi.ac.uk/biostudies/api/v1/studies/S-EPMC8844404) lists mmc1 and mmc2, with no eye table. A check of the [preprint](https://doi.org/10.1101/2021.09.13.460058) established its identity only. Full text requests were rate limited. We found no direct confirmation of the two cell assessments. This restricts the conclusion to the conditional statement above.
