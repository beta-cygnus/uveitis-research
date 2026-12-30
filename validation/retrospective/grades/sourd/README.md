# When the b-wave falls but the estimated peak rises

**Decision for a retrospective review.** Keep the two wave amplitudes together. In both eyes of one primate the dark-adapted DA10 b-wave fell, yet the estimated peak above baseline rose. A reviewer using b alone could miss the change in the trough. Keep the local imaging finding on its own timeline. The later atrophy cannot be dated to the electrical test.

This is a reanalysis of an independent Oxford study of retinal inflammation after ocular gene therapy in **two nonhuman primates**. Both eyes contribute observations from the same animal. These animals do not constitute an independent uveitis cohort. [Sourd et al. (2026)](https://doi.org/10.1016/j.omta.2026.201726) and [supplement, Figures S3–S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/mmc1.pdf#page=7).

## How much does the trough matter?

Write A for the magnitude of the negative a-wave. If b runs from the same trough to the b peak, then P = b − A is the peak relative to baseline. This follows the [ISCEV measurement convention](https://pmc.ncbi.nlm.nih.gov/articles/PMC9192408/), which we cannot verify for every marker in this report. **P is calculated and shares information with b.** It is neither a separately validated measure nor a measure of local retinal recovery.

The table shows changes from baseline to week 10 in µV, using the summaries printed beneath the numbered recordings. Each entry lists **ΔA / Δb / ΔP**. DA is dark adapted and LA is light adapted. R and L indicate eye.

| Animal and eye | DA3 | DA10 | LA3 |
|---|---:|---:|---:|
| 1 R | +28 / +101 / +73 | +1 / +91 / +90 | +1.8 / +25 / +23.2 |
| 1 L | +1 / +61 / +60 | −19 / +22 / +41 | +4.3 / +59 / +54.7 |
| 2 R | −59.8 / −57 / +2.8 | −75 / −53 / +22 | −10.7 / −69.3 / −58.6 |
| 2 L | −94.2 / −87 / +7.2 | −83 / −69 / +14 | −7.1 / −28.4 / −21.3 |

For example, in 2 L at DA10, A fell from 214 to 131 µV. The b-wave fell from 291 to 222 µV. Their difference rose from 77 to 91 µV.

**Does it depend on which repeat is used?** We paired every baseline recording with every later recording within each eye and signal, keeping a and b from the same row and allowing half the last printed unit on each reading. The ranges below are extrema, not confidence intervals.

| Animal 2, change in µV | Right eye | Left eye |
|---|---:|---:|
| DA10 b | −68 to −39 | −81 to −55 |
| DA10 P | +8 to +34 | +6 to +24 |
| DA3 P | −3.45 to +6.15 | −8.95 to +23.45 |
| LA3 P | −60.85 to −56.45 | −25.25 to −17.15 |

The two DA10 directions survive every displayed pairing and rounding choice. DA3 P remains unresolved. In 2 R the two baseline DA10 b times are 44.9 and 69.7 ms, so the identity of the marked peak deserves review before interpreting the amplitude. The timing difference spans −24.5 to +2.1 ms. No claim about trace acceptability follows from the table.

## Can one gain account for the peak changes?

For each eye allow **any positive multiplier** on week-10 P and ask whether the same multiplier could recover baseline P across both dark responses. We even allow any value between the rounded repeat extremes. Where the gain intervals miss, a second, exploratory calculation asks how much additional error on P per date per signal would just restore overlap. This is a sensitivity threshold, without a measured noise floor. [Details and reproduction](Methods.md).

| Eye | Permitted DA3 multiplier | Permitted DA10 multiplier | Both dark overlap? | Extra µV for both dark | Extra µV if LA3 also shares the multiplier |
|---|---:|---:|:---:|---:|---:|
| 1 R | 0.6952–0.7481 | 0.6278–0.6882 | No | 0.547 | 6.547 |
| 1 L | 0.7209–0.8130 | 0.7734–0.8150 | Yes | 0 | 1.044 |
| 2 R | 0.9426–1.0327 | 0.6600–0.9167 | No | 0.680 | 18.193 |
| 2 L | 0.8410–1.0704 | 0.7447–0.9326 | Yes | 0 | 5.783 |

The two right-eye exclusions are fragile. Less than 0.7 µV of extra allowance removes either. Requiring one gain across light and dark responses is a substantially stronger assumption. Without extra error it fails for all four eyes. These tests concern P alone. They do not establish optical transmission, isolate a disease mechanism or identify which eye sustained more injury.

## What the images add

In [Figure 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/gr2.jpg), the authors mark subretinal infiltrates at week 8 in animal 2's left region 3 and outer retinal and retinal pigment epithelium atrophy there at week 12. They describe transient minor infiltrates in region 4 of the same eye at week 4. The right eye also has an infiltrate annotation in region 2 at week 8. The larger LA3 b-wave decline occurred in the **right** eye (58.7% versus 23.5%). The ERGs are labelled by eye with no matching regional readout. The eyes and regions cannot be used as exchangeable controls.

| Published material | What lines up |
|---|---|
| [S1, local OCT strips](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/mmc1.pdf#page=3) | 53 of 56 positions shown over seven visits. All three gaps are left region 3 in animal 2, at baseline and weeks 2 and 4. Seven of eight named tracks have panels at both ERG dates. |
| [S2, foveal OCT](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/mmc1.pdf#page=5) | All 28 positions shown, covering four eyes at both ERG dates. A central section cannot supply the missing regional baseline. |
| [S3–S4, eye-level ERG](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/mmc1.pdf#page=7) | Baseline and week 10 only in these panels. Week 10 lies between the two annotated local findings. Neither week 8 nor week 12 has a displayed ERG. |

The authors reported no clinical media opacity or anterior chamber or vitreous cells during follow-up. That statement supplies no independent, graded visibility trajectory. Panel presence does not guarantee registration or gradability. An absent strip does not establish absent disease.

**Use in Bristol.** An archive with linked a and b measurements can support a review of which trough and peak were labelled. Require dated, comparable fields and separate inflammation, injury and visibility assessments before asking whether a local lesion explains an electrical change. This example demonstrates why the latter claim must stay open.

[Plan](Plan.md) · [Source checks and calculations](Methods.md) · [All changes](changes.csv) · [OCT coverage](coverage.csv) · [Exact gain results](gains.json)

[Direct check of the trough reference on all 24 graphs](Markers.md) · [Fellow-eye comparison allowing separate eye and response multipliers](Ratios.md) · [Stricter shared model](Common.md)

[A separate Oxford mouse comparison](../orlans/README.md) has the same direction for b and P in 62/62 coded eyes at DA10. A change in direction in the illustrated primate should not be generalized.

[Which eyes change the summary when both local strips are required?](Selection.md)
