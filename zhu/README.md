# A fragile bound from two changes in a related mouse report

**The plotted summary bars alone cannot establish a verified case of falling fundus grade and declining function in the same eye.** They illustrate how close an inference can come to depending on a single pixel or an unstated assumption about the unit.

This post hoc check concerns the middle series in [Zhu et al., 2025](https://doi.org/10.1167/iovs.66.5.9), the scoring reference cited by Shayan et al. The two papers share authors. Zhu reports masked fundus grades and a separate electrical response. Figures 1B and 3B show changes from week 0 at week 4. Both bars point downward, meaning lower fundus grade and lower dark-adapted ERG b-wave amplitude. The corresponding time courses in panels A agree in direction. This is a selected example, with no comparison between groups.

The captions report 12 per group pooled across three experiments, with means and standard errors (SEM). The [methods and captions](https://pmc.ncbi.nlm.nih.gov/articles/PMC12060075/) describe longitudinal follow-up and animal IDs as random effects. They do not give a common roster for these two change bars, an explicit eye-versus-mouse denominator for each, or a per-visit attrition ledger. The representative traces do not link all measurements. The [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12060075.1/iovs-66-5-9_s001.pdf) shows immune-cell summaries.

## A conditional calculation

Suppose both bars summarize the same 12 complete units, with each unit contributing a week 4 minus week 0 difference. Suppose the SEM equals the ordinary sample SD of those differences divided by √12. For a negative mean of magnitude h and SEM e, the minimum number with negative change is bounded below by

`ceil(12 h² / (h² + 11 e²))`.

The magnitudes of the negative changes must sum to at least 12h. By Cauchy–Schwarz, the square of this sum is at most their count times the sum of all squared changes. The latter sum equals 12(h² + 11 e²). Subtract 12 from the sum of the two count bounds and clamp at zero to bound overlap. No independence assumption is needed. A modeled SEM, unpaired differences or unequal contributing sets would break this argument.

| Reading stress | Minimum grade falls | Minimum ERG falls | Minimum overlap, conditional |
|---|---:|---:|---:|
| Stroke centers | 8 | 6 | 2 |
| ±2 pixels per edge | 8 | 5 | 1 |
| All measured dark stroke rows | 8 | 5 | 1 |
| ±3 pixels per edge | 7 | 5 | 0 |
| Dark stroke rows plus one pixel | 7 | 5 | 0 |

Zero is a lower bound, not evidence of zero cases. Because a small additional allowance removes the positive bound and linkage is unverified, this example is unsuitable as confirmation. Neither the retinal inflammation grade nor the electrical response is a separate structural damage endpoint.

## Check the reading

Use the [open PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12060075.1/PMC12060075.1.pdf) image objects on pages 4 and 6, with y counted from zero at the top. The axis, mean and error-cap stroke rows are 993–996, 1325–1330, 1404–1407 in Figure 1B and 3905–3910, 4153–4164, 4242–4249 in Figure 3B. The mean height and error length are distances between consecutive strokes. The common vertical scale on each bar cancels. Conservative bounds use the shortest height and largest error. The two image objects have different resolutions, so these are reading stresses only.

Run `python -B zhu.py` offline. Optional `python -B zhu.py --pdf FILE.pdf` checks SHA-256 and the dark rows using pypdf and Pillow. The local PDF and images are excluded.
