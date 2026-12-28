# What can the terminal clinical grade miss?

In this 14-rat example, **3 to 6 of the six nonzero structural histology scores** could occur in right eyes with a day-14 clinical grade below 2. This bound depends on interpreting the clinical plot as mean ± standard error across rats and the histology plots as one right eye per rat. The data **do not force a single nonzero structural score in a clinically grade-zero right eye**.

This is an adjacent check on a retrospective grade filter. Grade 2 is the first category explicitly describing anterior chamber haze in [Crabtree et al. (2022)](https://doi.org/10.1371/journal.pone.0270972). A grade below 2 can still indicate an abnormality. Neither a clear retinal view nor absence of inflammation follows. The endpoints differ from vitreous and fundus grades. Nothing here establishes structural worsening, an individual trajectory or retinal function.

[Do the clinical scores actually fall?](change/README.md) Day 12 versus day 14 requires at least one bilateral average decline among the six animals, yet permits zero to six declines in the corresponding right eyes.

## What the paper identifies

The paper’s tissue collection section puts histology on right globes at day 14. [Figure 3b–c](https://doi.org/10.1371/journal.pone.0270972.g003) describes one point per eye averaged across two masked observers. The statistical analysis paragraph also refers to averaging histological scores between eyes. **If that conflicting sentence applies to the plotted histology observations, withdraw all right-eye interpretations.** No raw identifiers, individual observer grades or cross-panel pairings were available for this check.

By marker shape, the infiltrative scores are four circles (2, 2, 4, 4), five squares at 1 and five triangles at 1. The structural scores are four circles (1.5, 1.5, 2, 3), with four zeros and one 0.5 in each of the other shapes. All counts and sample means and SDs agree with the accompanying text to reported precision. Marker position within a shape does not identify an eye.

Across **every** within-stratum pairing, eight structural zeros and both 0.5s accompany infiltrative grade 1. The four structural scores ≥1.5 accompany infiltrative grades ≥2. At the upper end, anywhere from zero to two eyes can have both infiltrative grade 4 and structural grade ≥2. These are recorded observer averages. In particular an average of 0.5 does not demonstrate reader agreement.

## How much depends on the clinical error bars?

[Figure 1](https://doi.org/10.1371/journal.pone.0270972.g001) shows group summaries of bilateral clinical averages. Assume the same complete strata of 4, 5 and 5 rats in display order, one score per eye in {0, 0.5, 1, 2, 3, 4}, no cross-stratum matching and no known side or rat linkage within a stratum. Each entry counts possible right-eye clinical grades among **the same six structural positives**. Extrema need not occur together.

| Day-14 constraints | Grade below 2 | Grade below 1 | Grade 0 |
|---|---:|---:|---:|
| Mean and upper SE cap, ±2 pixels | 3–6 | 1–6 | 0–5 |
| Both, ±4 pixels | 3–6 | 1–6 | 0–6 |
| Mean ±2 pixels and any nonzero spread | 2–6 | 0–6 | 0–6 |
| Mean alone, ±2 pixels | 1–6 | 0–6 | 0–6 |

The [second derivation](audit/README.md) reaches the same 3–6 range using only nonnegative scores and the height of the standard errors. It allows independent scale and pixel variation.

**Why the lower bound is three.** The day-14 means compatible with the grade grid are 1, 0.15 and 0.30. In the four-rat stratum all four structural scores are nonzero. All right eyes at grade ≥2 would consume the entire clinical sum of eight, forcing every rat mean to equal 1 and contradicting nonzero spread. In the next stratum the entire clinical sum across ten eyes is only 1.5. In the last, a right grade ≥2 needs a rat mean ≥1. For five values averaging 0.30 this requires a sample SE of at least (1 − 0.30)/4 = 0.175, even with the other four equal. The upper cap is too low for this, even with ±4 pixels. Thus each stratum contributes at least one.

For attainability, a possible four-rat profile is (0.25, 1, 1, 1.75). Right grades (0, 2, 2, 3) or (0, 0, 0, 0.5) can both yield that bilateral profile. These are mathematical witnesses. The [replay](crab.py) enumerates unordered rat profiles, checks squared SE limits using exact fractions, projects each profile to permissible right grades, and bounds overlap with structural positives. At ±2 pixels it also independently enumerates every orientation and placement of those positives. No probability is assigned to admissible profiles.

## Reproduction and provenance

Run `python -B validation/crab/crab.py` using the standard library. The [Dryad record](https://doi.org/10.5061/dryad.q83bk3jkq) lists the source spreadsheets. No file-level crosswalk was available in this check. The published images are not bundled. Optional `--raw DIRECTORY` verifies SHA-256 of the PMC open-access archive JPEGs saved locally as [fig1.jpg](https://pmc-oa-opendata.s3.amazonaws.com/PMC9387812.1/pone.0270972.g001.jpg) and [fig3.jpg](https://pmc-oa-opendata.s3.amazonaws.com/PMC9387812.1/pone.0270972.g003.jpg). Checksums verify the reference images, not the manual readings.

Pixel rows start at zero at the top. In Figure 1 (700 × 480), score 0 is near row 424.5 and score 2 near row 6. For day 14 at x ≈ 661, 675, 689 the manually read (bar, cap) rows are (216, 151), (394, 380), (362, 331). Pixel tolerances are sensitivity assumptions at fixed axis calibration. In Figure 3 (714 × 870), panel b rows ≈847, 799, 705 denote 1, 2, 4. Panel c rows ≈845, 820, 771, 747, 698 denote 0, 0.5, 1.5, 2, 3.

Numerical readings adapted from Figures 1 and 3, © 2022 Crabtree et al., [PLOS ONE 17, e0270972](https://doi.org/10.1371/journal.pone.0270972), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The bounds and interpretation are secondary calculations.
