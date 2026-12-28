# Which week-0 value did the dot use?

**Keep the eye-specific baseline in the export.** [Shayan et al., Statistical Analysis, ERG results and Fig. 4B](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) (P18, P21, P41) report changes from week 0, eye dots and mouse summaries after averaging the two eyes at each time. The natural reading is a change from each eye's own baseline. We found no explicit formula identifying the reference for each eye dot. A bilateral reference is a hypothetical challenge only. It is not evidence of the authors' analysis choices.

With the six in-band slots fixed, the [full range of compatible counts](Sharp.md) also accounts for opposite offsets in the two eyes of each mouse.

[Why the initial gap remains hypothetical](Context.md)

## Same plotted changes, different answers

Use one invented assignment to the first display, Reg-2.3. Six of ten eye slots fall within 5 µm of baseline thickness at week 12. Keep their identities fixed and count eyes below **their own** initial dark b-wave amplitude at weeks 8 and 12.

| Construction | Both visits below | Both ≥50 µV below |
|---|---:|---:|
| Equal starting values in each pair, own-eye reference | 3/6 | 2/6 |
| Unequal starting values in four pairs, bilateral reference | 0/6 | 0/6 |

Give the five mice arbitrary week-0 means of 360, 380, 400, 420 and 440 µV. The later absolute reading always equals that mouse mean plus the assigned plotted change. In the second construction only, lower one eye's starting value by 70 µV and raise its fellow's by 70 µV in each of the first four mice. Each lower starting value belongs to an in-band eye. Both eyes of the fifth mouse are in band and each receives a positive change at one visit. All absolute readings stay positive.

The two constructions preserve the same later values, all 30 plotted b-wave changes and all five invented bilateral trajectories, hence their means and SEMs. The [thickness assignment](../../../../thickqa/witnesses.csv) repeats locations 2 and 6 for bar 12a. Both thickness caps fit within 0.55 pixel. The [ERG dots and caps](../../../../errors/centres.csv) fit within 0.11 and 0.36 pixel respectively after centring weeks 8 and 12 on the reported means. We do not seek to reproduce other panels, trace identities, the true longitudinal pairing or reported tests.

**What survives?** The [two-pixel result](../README.md) still guarantees one in-band eye with both plotted deficits at least 52.84 µV. Under a bilateral reference the adjustment to each change is half the initial gap between fellow eyes. If all such gaps were ≤100 µV, at least one in-band eye would still be ≥2.84 µV below its own baseline at both dates, absent further errors. Without reference verification, describe negative plotted changes.

Run `python -B -S reference.py` here. The example was constructed after inspecting the charts and is a sensitivity test, without an estimate of actual eye asymmetry.
