# Which observations were assigned independently?

**Two cages were randomized in the Shayan cohort.** Five mouse averages describe each cage. The bilateral observations can help evaluate measurement, but those observations cannot distinguish diet from a difference specific to the two cages. The authors explicitly identify this limitation.

## Source check

The [NIH author manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) for [Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312) provides unusually useful detail.

| Location | What the paper reports | What to retain in a retrospective comparison |
|---|---|---|
| Animals, P9 | One cohort, five mice per group and no exclusions | Keep every mouse and both eyes in the original denominator |
| Dietary intervention, P11 | Two cages assigned to diets, one cage per group | The independent assignment is at the cage level |
| Statistical analysis, P18 and caption P41 | A bilateral mean per mouse and five such means per group | Mouse averages determine the displayed group summaries |
| ERG results, P21 | Between-group comparisons of the dark-adapted b-wave change at weeks 8 and 12 | Descriptive differences of +108.0 and +71.8 µV, respectively |
| Discussion, P31 | Cage-specific effects cannot be separated from the dietary condition | Retain that qualification even if every original eye record is recovered |

This agrees with [ARRIVE 2.0, item 1b](https://arriveguidelines.org/arrive-guidelines/study-design/1b/explanation), which gives a whole-cage diet as an example of a cage-level experimental unit. The [CONSORT cluster extension](https://www.bmj.com/content/345/bmj.e5661) explains why one cluster per group leaves the treatment and cluster effects confounded.

## Two possible allocations

Hold the observed trajectories fixed under a sharp null of no effect of assignment on any response. With two equally likely allocations of two cages to two diets, the label swap changes any signed difference D to −D. Both have the same absolute size. The ordinary exact two-sided tail fraction for |D| is 2/2. Even the most favorable directional tail for a nonzero difference is 1/2. Repeating measurements within a cage does not add allocations. Nor does subtracting the light-adapted contrast from the dark-adapted contrast.

This calculation describes randomization resolution under those assumptions. It does not test whether an effect exists in other cages, establish equivalence or reproduce the paper's mouse-level repeated-measures model. The separation of the observed groups is still worth reporting. A cage effect that is constant on the additive voltage scale across visits cancels in a change score. The two cages cannot test whether their trajectories would have changed in parallel.

## What would change for Bristol?

Record the assignment unit before importing individual eyes. Keep animal, eye, session and acquisition channel as separate fields. Verify whether both groups were represented in independent assignment units and whether session coincides with condition. If treatment is tied to one cage per condition, describe trajectories in those groups. A separate grade, calibrated signal or more measurements within those cages cannot resolve the allocation question.

[Supplement check](shayan/README.md) · [Comparison plan](Plan.md) · [Earlier group calculation](../next/limits/Contrast.md)

Run `python -B -S assignment.py` in this directory for the printed means and label swaps. Add `--xml PATH` with the [pinned source](shayan/sources.csv) to check the allocation and caveat against the original text. No original documents are distributed.
