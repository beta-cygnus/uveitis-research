# Which vitreous grades matter?

A one-category reread can overturn either week 7→8 result **only across the grade 1/2 boundary**. One eye-visit edit cannot overturn both mice's results. Two upward 1→2 changes could, including under a shared change to a scoring convention if both affected records met the relevant conditions. Nothing here estimates error rates or asserts a source error.

## What the rubric establishes

[Shome et al., Table 2, §§2.3–2.4 and 3.3](https://doi.org/10.3390/biomedicines11072022) assign each eye a vitreous grade V from 0 to 4 and sum the eyes. Across nine focused OCT images, the first three categories use fewer than 20, 20–60 and 60–100 white spots. Grade 2 also describes small aggregates in one or two images. Grades 3 and 4 concern large aggregates in two or three and at least four images respectively, with location qualifications. **60 appears in both printed bands.** The count alone cannot settle a grade.

The paper describes obstruction of a retinal view with dense clumps. V ≥2 is a sensitivity assumption. We found no paired lens-opacity or image-quality series or numerical grader agreement for these eyes. The fundus section mentions masked checking of an unmasked assessment. The OCT section provides no separate reliability estimate. The authors also note selection for more severe findings. A missed vitreous category and an under-read retinal feature are different assumptions.

## Minimal checks on the archive

**M4, paired directions.** V falls 6→1 and fundus structural S rises 3→4. The five-point V drop exceeds any single eye's four-point range, so both eyes fall. One retallied point can reduce that gap to four. For the same-eye result to disappear, the S-rising eye must have recorded V 2→1, reread as a tie, and its fellow must fall 4→0. Either ruling out that extreme fellow-eye trajectory or confirming the original earlier split was 3+3 protects the result against one V edit. This concerns recorded S. Its [visibility counterexample](../model/README.md) still stands.

One hypothetical M4 history survives **every** single V edit while keeping both grades flat after correction. Let V be (3,3)→(1,0), S (1,2)→(2,2) and OCT retinal-layer R (2,3)→(3,4). Both earlier eyes remain eligible at V ≥2 and both fall. One missed S category in the first eye and one missed R category in each would suffice. Conversely, finding an earlier R of 4 in either eye would exclude any such joint flat explanation with a one-category cap.

**M6, corrected retinal-layer rise.** V falls 3→2 and R rises 3→5. Allow at most one missed R category per eye at V ≥2. Recompute eligibility after the V reread. Avoiding every corrected R rise requires the earlier V split 1+2 to become 2+2, plus **a one-category recorded R increase in each eye** and a miss in each earlier eye. If both rising eyes must also show V declines, later V must be 1+1. To rule out this explanation it suffices to establish any one of the following.

* One earlier eye definitely had V ≤1 after review, or one eye's earlier R was adequately observed with no missed category.
* The absolute difference between the two R grades changed across visits. Adding one per eye preserves that difference. This check needs separate grades but no side alignment.
* The original week-7 V split was 0+3. A single step cannot make both eyes eligible.

The V decline itself is fragile. A single edit can instead make its total flat. That edit always leaves the corrected R rise forced. Holding eligibility fixed at the plotted V or raising the threshold to three also preserves the R result under all single V edits. A rise in R does not establish irreversible injury or identify the eye with falling V.

**Check identity before precision.** Eye labels are already arbitrary. A hypothetical swap of only M4 and M6 week-7 V totals preserves every group summary of V but can remove both guarantees. M4 could have V (1,2)→(1,0) with S (1,2)→(2,2). M6 could have V (3,3)→(1,1) with R (1,2)→(2,3) and an earlier missed R category per eye. This artificial linkage failure illustrates why the cross-panel mouse key matters.

## Replay

Run `python -B check.py` from here. The standard-library check uses sibling [source paths](../source/paths.csv), every allowed bilateral split and all single-step V changes. Add `--article PATH` with the original [PMC XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC10377264.1/PMC10377264.1.xml) to check source hash and selected text anchors. `--base DIRECTORY` overrides the parent of `source/`.

In [stress.csv](stress.csv), 1 means the stated predicate holds. `up12`, `down21`, `other` and `one` allow at most one V edit per mouse in the indicated direction, another boundary or any direction respectively. `one_total` budgets one edit across both mice. Forced means every allowed assignment, possible means at least one. Different columns can use different assignments. All statements keep S and R recordings fixed and use the [joint model](../joint/README.md) for interpreting R.
