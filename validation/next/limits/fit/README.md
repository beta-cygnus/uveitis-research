# Would a different section change the wording?

**Deprioritize a public-data clearance study.** These Bristol scans can show how the choice of section affects an optical count. They cannot tell us that a reader missed inflammation. The volumes stop at day 14. The public archive lacks the original eye-level decisions, masked readability assessments and intended day 21 to 35 comparisons.

## A check on the same 21 eyes

The earlier [three-section analysis](../../planes/README.md) tested the direction of a count difference. Here a section is positive if the fixed detector found **at least one optical peak**. A loss means positive then zero at that file index. Day 0 to day 6 (TX12) or 7 (TX13) is an early interval. It cannot test the disappearance of an established inflammatory episode.

| First index | Other index | First-section losses | Other section positive at follow-up among losses |
|---|---|---:|---:|
| 256 | 136 | 1 eye | 0 of 1 |
| 136 | 256 | 3 eyes in 3 mice | 3 of 3 |

The first row follows the [analysis plan](Plan.md). Swapping the reporting order is a post hoc control. Both rows use the same images, 21 eyes and 15 mice, with the trace screen passing at both positions on both dates. The apparent incremental yield changes while the combined observation stays fixed. Counting a detection at **either** section, only one eye goes from positive to zero across the pair.

In that eye, TX12-E2 left, the center went from 5 to 0 and index 136 from 0 to 0. The mirror position 376 also went from 1 to 0. But three of the other ten sampled positions were positive at follow-up, including 216 with 1 then 6. All 11 passed the screen. The different file positions sample one raster. They are neither orthogonal views nor independent replicates. Equal indices do not guarantee equal anatomical fields.

**Selection matters.** At least one peak occurred somewhere on each date in all 17 eyes (14 mice) with 11 passing pairs. Within those same eyes, choosing two positions *after* seeing the counts could show a loss with a later positive elsewhere in 9 eyes (8 mice). Using any two passing positions in the 26 sampled eyes permits this in 12 eyes (10 mice). These are opportunities to select a story. They estimate no frequency of missed disease. The center was already known to be unusually crowded. More positions also give more chances for false detections.

## Coverage and eligibility

- The [directory audit](../../../pairs/README.md) identified 113 direct labels and 84 distinct-day comparisons. Across all dates we set aside 30 comparisons from disputed mouse codes, 12 more lacked paired measurements on this grid and 42 were available in 30 eyes of 19 mice. Of these 42, 37 passed the center screen at both visits. The only center loss was the example above. Dates and fellow eyes overlap.
- The main early comparison contains **all 26 undisputed eyes** of 15 mice from 34 nominal matches, with eight set aside. Five eyes failed the center screen. Of 21 that passed, 20 stayed positive and one lost detection. The primary-eye subset contributed 13 passes and the one loss. All eight passing fellow eyes stayed positive. Retaining flagged centers would still give only one loss.
- For day 6 or 7 to 14, 17 nominal matches included eight disputed and four unsampled. Five measured eyes passed the center screen. None showed a center loss. These five are also in the earlier interval.

## A narrower reason to use the Bristol pilot

Verify which views informed a recorded claim before choosing one as representative. [Ward's thesis and the Bristol methods](../../Impact.md) already describe multiple orientations and masked reading. The [pilot](../../pilot/README.md) could measure how many *original decisions* would change, provided original reports and comparable views survive in a suitable experiment. If the review already reconciled those views or made a local claim, stop. No claim here concerns cell identity, field visibility or the accuracy of a laboratory's interpretation.

## Replay

Run `python -B -S positions.py` in this folder. Optionally add `--outputs PATH` for the parent of the earlier OCT-Pilot and Bristol-Models packages to reconstruct [visits.csv](visits.csv) from `OCT-Pilot/data/inventory.csv` and `Bristol-Models/foci/data/scans.csv`. No downloads. Add `--write` only to regenerate [results.csv](results.csv) and, with the optional input, visits. Both inputs are checked against their LF-normalized digests.

Each visit records the [fixed detector counts](../../planes/README.md) at score ≥5 on the original 11-index grid. Blank count cells indicate unsampled visits. `flagged` lists positions with more than 25% weak trace blocks, an engineering screen that cannot replace a reader. Results give distinct eyes or distinct mice per column and time window. Mouse counts can overlap. `paired_136` and `paired_376` require that index and 256 on both dates. The final twelve columns partition center losses by the comparator's status, requiring all specified index pairs. `any_choice` asks whether at least one ordered pair of passing positions can show an exception. The 11-position subset requires all eleven pairs to pass.

**Non-commercial research only.** Derived from Lindsay Nicholson and Amy Ward (2023), [3D OCT Images of Murine Uveitis](https://doi.org/10.5523/bris.ypfrg4sz8jwi2ehjqjubbq526), University of Bristol. Contains information licensed under the [Non-Commercial Government Licence v2.0](https://www.nationalarchives.gov.uk/doc/non-commercial-government-licence/version/2/). No original scans included. No institutional endorsement.
