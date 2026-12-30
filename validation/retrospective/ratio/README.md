# Can two unlinked charts force a shared decline?

**Only conditionally.** One reading of [Marie et al., Figures 6B and 7B](https://pmc-oa-opendata.s3.amazonaws.com/PMC13473012.1/PMC13473012.1.pdf#page=10) would require at least one eye with a lower vitreous grade and a lower normalized ERG b-wave response over roughly the same period. The guarantee disappears under plausible alternative readings. No named eye or absolute amplitude is recovered.

We chose the middle exposed group in the high-dose study because [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13473012/#Tab2) shows six animals retained through week 13 and no scheduled week-4 removals. Assume the same 12 eyes contributed once at each visit, both eyes were graded, and each eye’s normalization remained fixed. This was an exploratory choice after reviewing the charts.

* **Vitreous grades.** Each animal contributes its higher eye grade. In the cluster around day 28 we read one mark near 3, three near 1 and two near 0.5. The last cluster appears to be all zero. If all six early marks represent positive grades, at least one eye in each animal must have fallen. But the Figure 6B caption lists only integer grades. Keeping only the four unambiguous positive marks weakens that minimum to four. The [methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13473012/#Sec15) specify day 85 as the last high-study exam, while the [Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC13473012/#Sec31) give a combined schedule through day 91. We cannot verify exact synchrony with the ERGs.
* **Normalized b-wave.** Figure 7B shows 12 apparent eye marks at each of weeks 4 and 13. The axis is percent of baseline. On the original embedded image, row 1393 represents approximately 55%. With ±7 pixels allowed per center vertically, nine early marks remain above that amplitude and ten late marks below. At least 9 + 10 − 12 = **7 eyes** must have crossed downward, without matching the dots.
* **Overlap.** Under the more inclusive grade reading, at least 6 + 7 − 12 = **1 eye** would have both declines. With four clear positive marks this lower bound is zero. So is the bound if only five of the six marks are accepted, or if one pivotal ERG dot is uncertain enough to remove the separation.

| Allowed vertical shift per ERG mark | Minimum ratio decreases over all matches | Minimum joint, four positive animals | Minimum joint, six positive animals |
|---|---:|---:|---:|
| 0–1 pixels | 8 | 0 | 2 |
| 2–7 pixels | 7 | 0 | 1 |
| 8 pixels | 6 | 0 | 0 |

The sensitivity settings are hypothetical. Pixel shifts preserve the assumed dot count. A mistaken dot identification is a separate uncertainty. Verify the grader scale, eye roster, dates and normalization before treating this as an observation. The [article](https://doi.org/10.1038/s41434-025-00556-3) reports nonpublic underlying datasets. Its terminal histology does not establish two injury observations per eye. No independent field-readability judgments or accepted absolute ERG series are available in these charts. [Q1–Q3](../../PLAN.md) remain open.

**Replay.** Run `python -B -S check.py`. The [checker](check.py) compares the best threshold bound to an attainable matching after moving marks in the directions most favorable to avoiding declines. Add `--pdf PATH` without `-S` and with pypdf and Pillow to verify the original file and ink near candidate positions. Inspect pages 10 and 11 visually as well. This ink check cannot identify eyes or resolve overlapping marks. All chart coordinates refer to the original embedded images at 1920 × 2500 and 1350 × 1747 pixels with the origin at upper left. Original positions read and analyzed from Marie et al., Figures 6 and 7, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), checked 30 December 2026 UTC.
