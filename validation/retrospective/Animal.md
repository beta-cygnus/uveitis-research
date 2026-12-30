# Is the larger b-wave change the same in µV and percent?

**The ordering changes in 8 of 12 right eyes for at least one comparison.** These are existing minipig recordings from [Kiraly et al.](https://doi.org/10.1167/iovs.66.1.48) in an ocular safety study. All comparisons use each eye's own baseline and follow-up, 53 or 54 days apart. The finding tests the reporting choice in the [Shayan comparison](Adaptation.md). The conditions and species differ. These records cannot estimate a corresponding frequency in uveitis.

## Within-eye results

At each dark-adapted (DA) step compare the change in the reported b amplitude with the change in the light-adapted (LA) single-flash b amplitude. In the relative comparison divide each change by its own positive starting value. The same LA record is reused across the six comparisons. A larger change can also mean a smaller loss.

| DA step | DA larger on both scales | DA larger only in µV | DA larger only in percent | LA larger on both scales |
|---:|---:|---:|---:|---:|
| 1 | 4 | 4 | 0 | 4 |
| 2 | 8 | 2 | 0 | 2 |
| 3 | 10 | 0 | 0 | 2 |
| 4 | 10 | 0 | 0 | 2 |
| 5 | 10 | 0 | 1 | 1 |
| 6 | 9 | 0 | 2 | 1 |

There are nine switches across 72 comparisons, with two in B416. No tie or sign switch is introduced by allowing each printed field ±0.005 µV. Four combinations of endpoint errors per date give 16 corners per comparison, sufficient because each expression is monotone in each input on the positive domain. Rounding is only one source of uncertainty.

* **B416 OD at step 6.** DA b increased by 62.15 µV and LA by 69.81 µV. The DA advantage is −7.66 µV in absolute units and +9.87 percentage points relative to baseline. This eye also has terminal atrophy and inflammatory cell scores. There is no earlier paired pathology grade to date either finding. A larger electrical change cannot establish local tissue preservation.
* **All animals at step 1.** The median within-eye DA advantage is +31.64 µV and −20.79 percentage points. After setting aside B422 and B435 for the [orientation and timing flags](../next/pig/audit/README.md), the two medians are +31.64 µV and −27.27 points in the remaining ten. The 8 eyes with order switches are still present. This is a sensitivity analysis. It cannot identify which traces were accepted by the authors.

For a Bristol comparison, record the primary scale before looking at results. Show both when the starting levels are credible. Preserve every step, each side and the reason a measurement is excluded. An unstable or nearly zero baseline can make percentages unusable. Do not infer equal physical stimuli from a shared step number or treat repeated eye comparisons as independent trials.

## Reproduce

Run `python -B -S animal.py` in this directory. It checks [the derived table](animal.csv) against the [printed fields](../next/pig/printed.csv), all dates and all 1,152 rounding corners. The signs +1 and −1 indicate the DA or LA change is larger respectively. Only same-side single flashes enter. The review column flags particular DA concerns, without assigning trace acceptance to the other rows. See [source and unsuccessful publication matching](../next/pig/Source.md) for details.

Derived from the Institute of Animal Physiology and Genetics, Czech Academy of Sciences [ERG archive](https://doi.org/10.5281/zenodo.15130305) and [Kiraly et al., Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11756606/#tbl2) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include selecting paired right-eye readings, subtracting visits, normalizing by baseline and comparing the two scales.
