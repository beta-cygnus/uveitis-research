# What can a human summary table establish?

**No recorded anterior relapse does not settle the retinal question.** One published table lets us put limits on overlap with structural findings and later abnormal retinal function, conditional on complete eye-level summaries. No source examined here reports the target sequence of a vitreous grade fall, structural grade rise and simultaneous ERG amplitude fall in the same eye.

## The usable joint information

[Souto et al., 2026, Table 1, p. 189](https://link.springer.com/content/pdf/10.1007/s10633-025-10080-9.pdf#page=5) report 42 eyes of 21 people with Vogt–Koyanagi–Harada disease. Among 28 eyes with subnormal full-field electroretinography (ffERG) at month 48, nine had chorioretinal atrophy at month 12 and twelve had fibrosis then. In this same stratum, anterior uveitis relapse episodes through month 48 had mean 0.6, SD 1.4, median zero and range 0–5.

**Conditional result.** If all 28 eyes contribute integer counts and the printed mean and sample SD are rounded to one decimal, 5–8 eyes can have had any anterior relapse. Thus 20–23 eyes had zero recorded anterior relapses. In that subset the possible overlaps are

| Month-12 finding in eyes with subnormal month-48 ffERG | Eyes with zero recorded anterior relapses |
|---|---:|
| Chorioretinal atrophy | 1–9 |
| Fibrosis | 4–12 |

The article does not report these joint counts directly. The calculated bounds allow the findings to overlap. Do not sum them, convert eyes to people, or infer the posterior segment was quiet. The calculation uses the table row specifically labeled anterior relapse. The article's broader clinical relapse definition also covers posterior events.

### How fragile is the minimum?

The bound of four for fibrosis falls to three if just one eye lacked a relapse summary. The corresponding atrophy minimum falls to zero. Ignoring the reported SD removes both positive minima. Using population SD or enforcing the other two columns of the relapse row leaves the displayed intersections unchanged. See [all eight assumptions](limits.csv).

The actual denominator of each row is important. For example, the presentation fluorescein scores in the two strata would average to 5.8 using the column sizes, whereas the total is printed as 6.1. This discrepancy concerns another measure and cannot establish missing relapse data. It cautions against treating every column size as a verified row count. Neither assumption about completeness nor the actual intersection can be confirmed from a linked public table of observations. If relapse statistics are patient-level, adjusted or weighted, do not apply these bounds.

### What changes for an archive review?

The [study methods](https://doi.org/10.1007/s10633-025-10080-9) exclude media opacity and inadequate pupil dilation. The standardized functional baseline starts at month 1. The month-48 classification uses at least one amplitude below a reference percentile. That status can coexist with improvement and gives no measured percent fall. This selected human cohort cannot calibrate visibility error in a mouse or determine an ERG decline threshold.

A second, distinct precedent is [Mailhac et al., 2019, Table 3, p. 144](https://metrovision.fr/2019/2019_Mailhac_Five_years_MfERG_in_Birdshot.pdf#page=7). In 32 birdshot eyes from 16 people followed for about five years, vascular inflammation on fluorescein angiography and OCT outer-band abnormalities were each examined against multifocal ERG. The P1 amplitude coefficient for photoreceptor alteration was −145.46 nV (95% CI −273.56 to −17.36). N1 amplitude was associated separately with venous vasculitis. The [paper](https://doi.org/10.1016/j.ajo.2018.11.022) used longitudinal models accounting for correlated eyes and time. The separate associations cannot recover a three-way overlap. Lens changes during follow-up and a central multifocal response complicate transfer to full-field results.

**Decision.** Only pursue a same-interval test where an archive preserves eye identity, compartment-specific inflammation, structural change, measured amplitude, media clarity and measurement quality at both visits. Preserve missingness denominators. The studies support keeping these endpoints distinct and do not provide a human validation set for an animal model.

## Reproduce the bounds

From this folder run `python -B overlap.py` and `python -B test_overlap.py` with Python 3.10+ and the standard library. No source downloads are required. Only `--write` replaces [limits.csv](limits.csv).

For n eyes, the code tracks only total episodes S, sum of squares Q and count k with any episode, using bounded integer increments and requiring the reported maximum. A zero median requires 2k < n. It checks S/n and (nQ−S²)/[n(n−1)] against the reported mean and squared SD intervals with both rounding endpoints included. The smallest intersection follows by placing as many structural findings as possible outside the confirmed zero count. The [exploratory plan](PLAN.md) predates the exact run. Tests independently check the count limits by bounding Q at fixed k and S.

In limits.csv, `any` and `zero` count eyes among the indicated relapse denominator, and `atrophy_zero` and `fibrosis_zero` give separate intersections. The wide-rounding check allows ±0.10 instead of ±0.05 for both reported statistics. No individual data, inferred records, figures or patient identifiers are included.

Summary facts adapted from F. M. S. Souto et al., [Documenta Ophthalmologica 152, 185–196 (2026)](https://doi.org/10.1007/s10633-025-10080-9), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The bounds and sensitivity assumptions are new calculations. The article links supplementary summaries. No publicly accessible linked three-way data release was verified.
