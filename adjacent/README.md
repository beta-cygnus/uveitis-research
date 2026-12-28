# What can the same eye tell us?

**Preserve the eye label, the retinal location and the absolute ERG from each eye.** Two public nonhuman primate reports show why these fields matter. These are ocular gene therapy studies. The first specifically examines associated intraocular inflammation. The second includes an ocular safety cohort. Neither supplies validation in autoimmune uveitis, a treatment comparison, or a reliable estimate of how often the findings occur.

## Four eyes with direct labels

[Sourd et al.](https://doi.org/10.1016/j.omta.2026.201726) reported no visible anterior chamber or vitreous cells in either animal throughout follow-up. That is a study-wide negative observation. Figure 2 marks local subretinal infiltrates in both eyes of animal 2 and focal outer retinal and retinal pigment epithelium atrophy in its left eye by week 12. A separate vitreous assay also shows a signal in all four eyes at week 8. Neither observation is an ordinal clinical cell grade.

| Eye | Macular thickness, baseline → week 10 → week 12, approximate µm | Flicker ERG, baseline → week 10, µV | Light-adapted b-wave, same visits, µV |
|---|---:|---:|---:|
| 1 right | 248 → 276 → 256 | 116 → 118 | 147 → 172 |
| 1 left | 271 → 211 → 259 | 129 → 157 | 168 → 227 |
| 2 right | 250 → 233 → 236 | 113 → 45.3 | 118 → 48.7 |
| 2 left | 257 → 272 → 263 | 120 → 90.3 | 121 → 92.6 |

Between baseline and week 10, both left eyes show opposite directions of change in macular thickness and either electrical amplitude. The signs survive every pairing of printed ERG repeats and ±2 µm of chart reading uncertainty at each time. **The largest thickness drop and largest ERG drop were in different animals.** The apparent dip in 1 left largely reverses by week 12. The authors describe no significant macular change over follow-up. A plotted fluctuation alone cannot establish tissue loss. The local atrophy annotation in 2 left covers a different retinal location and was shown at week 12, two weeks after the ERG comparison.

Both eyes of each animal share conditions and differ in other exposures. Two animals cannot establish a side effect, correlation, classifier or general threshold. See [observations](eyes.csv) and [sensitivity results](changes.csv).

## Six right eyes with partially identified links

[Ferla et al.](https://doi.org/10.1126/sciadv.adt9354) reported eye-labelled vitreous grades but mostly anonymous ERG dots and grouped OCT findings. If the same six right eyes contributed throughout, **one or two of the six must combine** the following observations.

* Vitreous cell score fell at least one point from day 30 to the last scheduled visit (around day 84).
* Outer nuclear layer thinning was newly recorded between weeks 5 and 13.
* The scotopic oscillatory-potential amplitude ratio of right eye to fellow eye increased over weeks 5 to 13.

In the only three-eye block with this new thinning, two eyes met the score cutoff and two had new thinning. They overlap in at least one eye. Every late ratio in that block exceeds every early one, even with a four-pixel reading allowance. The same overlap holds using day 57 as the first grade. The count cannot identify a particular animal. **A single broken eye link could reduce the lower bound to zero.**

The result depends on the chosen ERG measurement. Only the oscillatory-potential panel retained this positive minimum at four pixels across the seven panels examined retrospectively. Higher ratios can arise if the fellow eye declines. At a two-pixel allowance a fellow-eye drop of about 20% could erase the weakest inferred absolute gain, or about 18% at four pixels. Without the fellow amplitudes, the guaranteed count with an absolute gain is zero. These examples do not show functional recovery or establish that lower cell grades predict damage.

See the [source guide](SOURCE.md), [two-variable bounds](bounds.csv), [three-variable checks](triple.csv), [retrospective plan](PLAN.md) and [post hoc extension](ADDENDUM.md). Keep the two studies separate.

## Replay

Use Python 3.11+ from this folder. Both commands are offline and use the standard library. The second checks the enumeration independently with set-size bounds.

    python -B adjacent.py
    python -B test_adjacent.py

Optional `--out NEW_FOLDER` on the first command writes fresh result tables. For the seven public source files, see [source checks](SOURCE.md). No source images, article texts or supplementary PDFs are bundled.

Figures and supplementary measurements © 2026 Sourd et al. and © 2025 Ferla et al., each [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transcribed, digitized and reanalysed selected numerical observations.
