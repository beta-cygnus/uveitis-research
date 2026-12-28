# What changes when “inflammation” means a different readout?

**No public same-eye numerical validation series was verified in this targeted follow-up.** One mouse study documents shared animals, multiple outcomes and loss of the view. Its plotted means are useful for deciding which records to retrieve. They cannot tell us how many individual eyes showed the pattern.

## Mouse evidence from a single study

[Chen et al., PLOS ONE 2013](https://doi.org/10.1371/journal.pone.0072161) link the ERG cohort to earlier imaging in the Results. We read ages 8 and 12 weeks in two spontaneous uveitis models. These ages bracket the reported onset of cataracts in R161H mice. The choices were made after seeing the data. Values below approximate the printed means.

| Readout | R161H, 8 → 12 weeks | AIRE-deficient, 8 → 12 weeks |
|---|---:|---:|
| [Fundus score, 2B/C](https://doi.org/10.1371/journal.pone.0072161.g002) | 0.90 → 1.49 | 1.01 → 1.69 |
| [Vitreous OCT intensity above reference, 4D/F](https://doi.org/10.1371/journal.pone.0072161.g004) | 81% → 55% | 52% → 61% |
| [Retinal thickness, 3C/D](https://doi.org/10.1371/journal.pone.0072161.g003) | 243 → 182 µm | 192 → 153 µm |
| [Dark b-wave amplitude, 7B/C left](https://doi.org/10.1371/journal.pone.0072161.g007) | 101 → 17 µV | 104 → 96 µV |

In R161H the vitreous signal fell while the fundus score rose. All four directions survived shifting each printed center by up to three vertical pixels. Five pixels removed certainty about the b-wave direction. In AIRE-deficient mice, for which the authors reported no cataracts, the two inflammatory readouts rose and thickness fell. The b-wave direction was unresolved even with two pixels. [Ranges](changes.csv) describe reading error alone and ignore sampling variation, eye dependence and attrition.

**Why the direction cannot be assigned to a particular eye**

* Figure 2 gives 16 and 21 mice. Figure 4 refers to the same eyes as Figure 2 but gives n = 8 and 6, respectively. Figures 3 and 7 cite 16–21 mice. The common roster by outcome, eye, visit and analysis is unknown. A change in who contributed could also account for the apparent disagreement.
* The article describes cataracts developing around 10–14 weeks and limiting fundus and OCT assessment beyond week 14. The Discussion is less restrictive about OCT. There is no serial eye-level quality key. The [representative ERG supplement](https://doi.org/10.1371/journal.pone.0072161.s001) shows ages **5 and 10** for these models, without individual identifiers.
* Vitreous intensity used adjusted background contrast. It is neither a direct measure of transmission nor a count of inflammatory cells. Thickness can fall as edema subsides. Neither thinning alone nor a new visible lesion proves new damage. An electrical signal near its floor is also hard to interpret proportionally.

## A separate check on the published view

[John et al., 2021, Figure 6 and preceding paragraph](https://pmc.ncbi.nlm.nih.gov/articles/PMC8988856/#F6) describe two longitudinal examples in a **post-infectious inflammation model**, a different setting. They describe progression in visible lesion number with improving vitritis in A and flag degraded imaging on day 2. Panel B is labeled moderate on the figure and mild in the caption. Neither has a public animal or side key, an ERG series or a calibrated clarity grade.

In A, a deep bright band in the **published OCT illustration** stood out by approximately 25 gray levels above adjacent strips in both sampled parts on day 2. On day 21 the contrasts were 81 and 68. The direction persisted after changing the strip offsets and scaling by the panel intensity range. In B, the day 21 locator failed in all ten profiles. A wider search recovered a band and gave opposite directions across the two parts relative to day 2. This failure is retained in the [profile table](profiles.csv). Left and right refer to parts of a picture, never eyes.

These data measure the rendered picture. They could reflect printing, field, structure, anatomy or display choices. Do not interpret a contrast increase as a measured change in optical transmission, as evidence of an artifact, or as a reason to correct an ERG.

## Archive decision

Ask first whether the archive contains the same **scheduled** animal, side and visit roster for fundus, vitreous, structure and a specified ERG waveform, with separate visibility, missing-view reason and ERG quality fields. Keep both inflammation measures on identical eligible rows. If one indicates a fall and the other does not, report each result separately. If the records contain only overall grades or different subsets, stop before assigning a rate to eyes.

[Further source checks](evidence.md) include same-eye rat follow-up, explicit exclusion of opaque views, and additional file-level checks. [Plan and limitations](PLAN.md) · [Reproduction](replay.md).
