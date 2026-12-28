# How much can a small thickness change hide?

**At least three of ten eyes had a total retinal thickness within 5 µm of baseline and a dark-adapted b-wave below baseline at week 12.** This is an intersection bound for one published mouse series, Reg-2.3, under the assumptions below. At least two of those three must also have a positive fundus score even under the less informative text-only reading. The plots identify no particular eyes.

The five-micron band was chosen after viewing the data. It describes the measurement numerically. It is not a definition of health, recovery or instrument repeatability. These observations do not establish a change in visibility or the date of an injury. **Total thickness can reflect swelling, loss or both.** The fundus score does not isolate vitreous activity. This calculation cannot validate the separate [Auckland grade analysis](../model/README.md).

## The argument in three counts

1. In [Shayan et al., Figure 3B](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/figure/F3/), the first week-12 bar contains eight distinct thickness marks. Even allowing two pixels of movement for each vertical coordinate and both axis anchors, **five** stay within ±5 µm of the eye’s own starting thickness. We give the two unresolved eye slots no credit.
2. In the [week-12 dark-adapted b-wave plot](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/figure/F4/), at least **eight** of ten eyes are below baseline. Seven are more than 50 µV below baseline. These are measured changes from week 0. The 50 µV threshold is illustrative.
3. In a common population of **ten** eyes, any set of five overlaps any set of eight in at least 5 + 8 − 10 = **three**. At least two overlap a set of seven. All ten fundus grades in [Figure 2B](https://pmc.ncbi.nlm.nih.gov/articles/PMC13842756/figure/F2/) are positive. The [written mean](https://doi.org/10.1016/j.exer.2026.111312) and plotted mean disagree. Using only the written value of 3.5 on a 0–4 scale requires at least nine fundus positives. That weakens each three-way minimum by one.

| Same eye, thickness within ±5 µm at week 12 | Minimum without requiring fundus positivity | Also positive by chart | Also positive using text only |
|---|---:|---:|---:|
| ERG below baseline at week 12 | 3 | 3 | 2 |
| ERG more than 50 µV below baseline at week 12 | 2 | 2 | 1 |
| ERG below baseline at weeks 8 and 12 | 2 | 2 | 1 |

The ten eyes belong to **five mice**. Three eyes require at least two mice. The last two rows need not refer to the same eyes. None of the observations requires that an eye entered the band from outside while its electrical response remained low. Individual linkage is needed for that stronger claim.

## How much could the amplitude differ?

Consider the least informative possible pairing. Give the five eyes closest to their starting thickness the five smallest defensible losses in ERG amplitude. Even then the fifth loss is at least **92.67 µV**. All ten plotted fundus grades are positive, so this adds no restriction to the electrical and thickness overlap. If one fundus score could instead be zero, a loss of at least **51.48 µV** is still forced among the others. That is an existence result for at least one eye. It supplies no estimate of the mean or proportion in any other experiment.

| Thickness band relative to baseline | Distinct marks certainly inside | Minimum with lower ERG | With positive fundus by text | At least one deficit this large among those inside, regardless of fundus |
|---|---:|---:|---:|---:|
| ±1 or ±2 µm | 2 | 0 | 0 | No positive minimum |
| ±3 µm | 3 | 1 | 0 | 13.46 µV |
| ±4 µm | 4 | 2 | 1 | 51.48 µV |
| ±5 µm | 5 | 3 | 2 | 92.67 µV |
| ±6 µm | 6 | 4 | 3 | 108.51 µV |

Each threshold is post hoc. The numbers are arithmetic limits rounded down for auditability, not measurement precision. See the [full threshold sweep](snapshots.csv) and [ordered lower limits](frontier.csv).

## What could change the interpretation?

* **Chart resolution.** At ±3 pixels, the ±5 µm band has four secure spots, eight responses are certainly below baseline and only six are certainly more than 50 µV below. The plain overlap is still at least two. One also has a positive fundus score even under the textual reading. The 50 µV overlap loses its positive minimum. At ±4 pixels, at least one electrical deficit in the band is still 44 µV or larger under the chart reading. The pixel allowance is the total coordinate allowance including rounding. It is not a statistical confidence interval.
* **Missing visits and overlap.** The [statistical methods](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) and figure legends describe five mice and both eyes per series. The [separate thickness review](../thickqa/README.md) found eight to ten distinct positions per bar. Overplotting and unpublished missing readings are both possible. The main lower limits need distinct observed positions to represent distinct eyes drawn from the same ten, with baseline differences correctly assigned. They do not require knowing the unresolved values or the source of the error bars. If one supported membership can be wrong, subtract one from the corresponding minimum, down to zero. Different underlying populations defeat the argument.
* **A change over time.** At two pixels [matching over every possible week-8 to week-12 assignment](transitions.csv) forces at least three signed thickness decreases, but only two decreases in absolute distance from baseline. At least one signed decrease shares an eye with a positive plotted fundus grade and a low week-12 ERG. A positive overlap for movement closer to baseline is not forced. A thinner retina can cross past baseline.
* **What the other measurements add.** The [separate fundus and ERG analysis](../mouse/README.md) gives change bounds using the two fundus readings. A [fellow-eye pairing check](../errors/README.md) examines what summary errors could tell us. No comparison between interventions is estimated here. Record amplitude, location, modality, visibility and the original eye labels for an archive test.

## Does the magnitude survive a different reading?

The [independent stress test](../critique/README.md) reproduces all 360 week-12 settings in this series. At a three-pixel allowance, a counterexample preserves the printed mean while removing the guarantee above 50 µV. The weaker result of at least two eyes within 5 µm and below baseline still holds. The [publication follow-up](../mouse/Follow-up.md) found no accessible source table resolving the grade discrepancy.

## Method and reproduction

The [plan](PLAN.md) records what was known before calculation. [Coordinates](positions.csv) are 0-indexed from the upper left in the published [Figure 3](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/347eed709d79/nihms-2223742-f0003.webp). For a vertical location y, upper and lower axis positions a,b and values H,L, the change is H − (H−L)(y−a)/(b−a). Evaluate every corner after independently perturbing each coordinate by ±r pixels. The week-12 anchors are 693.5 and 929.5 px for +20 and −10 µm. The five positions within the chosen band are at y = 817, 827, 851, 853 and 868. The two closest points are horizontally separated. Other [chart coordinates](../mouse/marks.csv) come from the separate review. At week 12 the b-wave loss is (y − 1482.5) × 400 / 248.5. Vary the zero and dot independently by r and the full span by 2r. These bounds deliberately allow combinations that need not share a common calibration.

For each interval compute conservative extrema by maximum bipartite matching. A guaranteed event cannot be avoided for a given pair of measurement ranges. Find the maximum number of avoidable events over disjoint assignments, and subtract it from ten. The maximum uses the graph of possible events. Unresolved slots have unbounded ranges. Marginal membership counts L₁…Lₖ together imply a common count of at least max(0, ΣLᵢ − 10(k−1)). All published series are evaluated separately. Each row uses its own premise.

From this folder, Python 3.11+ and the standard library suffice.

```sh
python -B bounds.py
python -B test_bounds.py
```

The tests compare the two independent sets of thickness and ERG markers, check extreme subsets, and exhaust small matching cases. Optional source replay uses Pillow, NumPy and SciPy with a local copy of the linked figure. Run `python -B measure.py FIGURE3.webp` to check the file hash, tick marks, 54 dark disk locations and four intensity thresholds. Only an additional write flag regenerates a CSV. No source image is included.
