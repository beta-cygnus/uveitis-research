# Does the published difference survive subtracting the a-wave change?

**Yes for the displayed group means, under the reported complete bilateral design.** Across weeks 8, 10 and 12 the dark-adapted difference between the two series stays positive after subtracting the a-wave change. If a and b share a trough, trace and voltage reference, a shift of that trough alone cannot explain this mean difference. No individual eye is identified. The published significance tests concern other endpoints and do not transfer to this calculation.

[Shayan et al., NIH manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) P9 reports no eye or animal exclusions. P18 and P41 specify five mouse averages of two eyes each per series. Use those weights. For complete pairs, each eye contributes exactly 1/10 to the mean regardless of which two eyes belong together. This identity does not hold for the SEM. Unknown eye pairing prevents reconstruction of the covariance between a and b. P14 supports using a as a positive magnitude. The [shared-trough assumptions](../../shayan/README.md) still apply.

## Which values to use

Let the contrast be series B minus A in `Δb − Δa`, with each wave's change measured from week 0. A and B are the first and second series within each plot of [Figure 4B](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp). Prefer the [reported b means](../../../../mouse/means.csv) in P21 where available. At weeks 8 and 12 the printed b differences are 108.0 and 71.8 µV. Within each bar a uniform movement of at most 0.344 pixel reproduces its printed mean on either reading with the original axis fixed. Across all 12 bars, mean dot rows and SEM cap midpoints differ by at most 0.65 pixel. Week 10 and the a means rely on the chart.

| Week | Nominal chart contrast, readings 1 / 2 | Chart ±2 px | Chart ±4 px | Printed b where available, ±2 px | Printed b where available, ±4 px |
|---|---:|---:|---:|---:|---:|
| 8 | 88.9 / 89.0 | 75.0 to 103.2 | 61.3 to 117.6 | 85.4 to 92.9 | 81.6 to 96.3 |
| 10 | 58.3 / 58.3 | 42.7 to 74.1 | 27.2 to 90.2 | same as chart | same as chart |
| 12 | 74.9 / 75.5 | 64.2 to 86.5 | 53.6 to 98.0 | 71.6 to 78.8 | 68.3 to 82.2 |

Values in µV, rounded for display. Intervals cover both transcriptions of the same figure and are digitization sensitivities. They do not quantify sampling uncertainty. Even if a were recorded with reversed polarity, the adjusted expression `Δb + Δa` retains a positive complete-data contrast on both readings at ±4 pixels.

## What a lost eye would change

As a post hoc stress only, delete one eye **in each series** from the complete records at one visit, losing both wave changes for that eye. Preserve the original b means before deletion to ±0.05 µV where reported. The lowest contrasts across the two readings at ±4 pixels are:

| Remaining weights | Week 8 | Week 10 | Week 12 |
|---|---:|---:|---:|
| Nine eyes equally | 34.8 | −22.8 | 30.6 |
| Five mice equally, lone eye has weight 1/5 | −2.4 | −59.5 | −3.8 |
| Four intact pairs, omit the fellow eye too | −8.9 | −70.2 | −3.7 |

At ±2 pixels the five-mouse stress retains positive lower limits of 4.57 and 2.05 µV at weeks 8 and 12 with printed b means. Ignoring those means permits negative limits. At ±4 pixels the script constructs actual sign-reversing examples under this hypothetical deletion. They reproduce both original b means exactly and all original SEM cap rows within four pixels. The examples yield −2.33 / −2.25 µV at week 8 and −3.26 / −2.76 at week 12. These are possible assignments by rank under unknown links, never reconstructed subjects. They are separate stress cases. An unobserved eye of unknown amplitude is a different problem and these deletion limits cannot bound its value.

## Check

Run [`python -B -S means.py`](means.py) in this directory, or supply `--root` pointing to the project. Reading 1 uses [marks.csv](../../shayan/marks.csv) and reading 2 [centres.csv](../../../../errors/centres.csv). Both use the same vertical calibrations. For a panel's two groups the intercept cancels. The contrast equals the positive tick slope times weighted mean row A minus weighted mean row B. Vary the two shared endpoint ticks and each marker by the specified allowance.

For an extreme weighted mean, exchange ranks until greatest weights fall on one end of the ordered dots. With printed means, subtract the all-ones vector from the integer weights. Only omitted and double-weighted markers then change the numerator beyond the original total. Place them at their extremal allowed rows and move the remaining markers uniformly to recover the original group mean. The script verifies feasibility of every such shift. Unknown wave matching permits the lost eye and its fellow to have different ranks in each column. The interval calculation leaves SEM unrestricted. The separate reversal check assigns five hypothetical pairs and verifies both cap heights using exact squared SEMs. None of these exercises estimates how often eyes are lost.
