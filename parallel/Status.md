# Bristol status and next decision

**All 23 tasks are complete, including a [mouse control comparison](../validation/profiles/mouse/README.md). The three external validation questions remain open.** [Compact kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Bristol-Same-Eye-Kit.zip) · [Start here](../START-HERE.md) · [Bristol handout](../Profiles.pdf) · [Five-minute demonstration](../Profiles.md) · [Four leads](../validation/leads/README.md) · [Reproduce the results](../validation/leads/Verification.md)

**All four available agent roles contributed.** The lead integrated the software and calculations. Parallel work covered source verification, independent mathematical checks, timing trials, the task schedule and a review of the lab workflow. [Current status](../TASKS.md) · [Register](../tasks.csv) · [Graph](../Mouse.svg) · [Individual updates](../UPDATES.md)

## What can run in parallel?

| Work | Evidence | Decision |
|---|---|---|
| All 23 tasks | [The two-stage proof](../validation/profiles/mouse/Timing.md) gives minima of 23, 14, 11 and 9 equal-duration steps for one through four workers. | Four reach the chain limit of nine. A fifth worker cannot shorten the graph under these assumptions. |
| Mouse table | [18 timed batches](../validation/profiles/mouse/Timing.md) gave 126.4, 275.7 and 239.5 ms with 1, 2 and 4 workers. | Use one worker for this calculation. The four-worker time was 1.89× the serial median. |
| First 16 tasks | [A matching schedule and lower bound](LeadSchedule.md) require 16, 9, 6 and 5 equal-length steps with 1, 2, 3 and 4 workers. | The chain takes five steps even with extra workers. Equal durations and free handoffs give a 3.2× ceiling. |
| Current profile batch | [18 saved trials](../validation/profiles/parallel/README.md) with 1, 2 and 4 workers had medians of 440.3, 495.1 and 359.7 ms. Fitting the first two gave a serial fraction above one. | Four workers were fastest at 1.224×. Amdahl's estimate was 45.3% too high. No extra infrastructure is warranted for an occasional run. |
| Earlier 57 research and 8 release tasks | [Seven verified schedules](Combined.md) have minimum lengths 65, 34, 24 and 20 steps with 1, 2, 3 and 4 interchangeable agents. The dependency chain is 20. | With equal durations and no overhead, four reach the minimum. The modeled speedup is 65/20 = 3.25× and the capacity used is 81.25%. |
| Specialist assignments | [Keeping the owners](owners/README.md) takes 22 steps including release checks. Both timing assignments can move to one qualified specialist for 20 if transfers cost nothing. [Nine schedules with setup](Cost.md) test that assumption. | With one extra recipient step per transfer, move just one for 21. With one lead step per transfer too, keep the assignments. Avoid duplicate reviews that cannot change a decision. |
| Released verification software | [166-command test](release/Results.md) measured 72.14, 39.10, 26.30 and 20.51 s. Four workers with the staggered browser schedule won every block. | Use four local workers here. Observed speedup was 3.52×. The previously fitted Amdahl fraction missed the four-worker time by +41.10%. The fresh fit missed it by +10.10%. Use observed times for planning. |

The profile release contains 40 older entries, 65 in the previous schedule and 16 in the profile phase. All 121 are complete. Seven further [mouse tasks](../TASKS.md) bring the total to 128 completed entries. The three questions below need original evidence and are excluded. The observed time is for checking the code. We have no matched serial run of research work. More workers cannot remove a dependency or supply an absent eye key.

## Three evidence questions remain open

**Start with one report whose wording might change.** An authorized site can work locally with the [compact form](../Review-plan.md) and [offline demonstration](../Review.md). The original grades, field comparisons and recording quality can be checked independently against the same experiment. An eye, side or date that cannot be verified must stay unlinked. Use the complete original roster for denominators. Keep all raw records on site.

1. **Q1 · Same-eye changes.** Retrieve the original animal, side, date and separate inflammation and structural components. An unchanged group mean cannot answer a claim about every eye. [Constructed Bristol examples](../validation/ward/alt/README.md) preserve all paired totals and both structural histograms while zero through four of four tied totals can conceal rises. Those are hypothetical allocations.
2. **Q2 · Visibility.** Confirm full field coverage, independent visibility and two masked readings. [Improved visibility](../window/Visibility.md) can explain a new appearance. Reappearance alone cannot date injury. Recheck images only if this could change the report.
3. **Q3 · Function.** Use comparable, accepted same-eye electroretinograms at both visits. Count singleton records and check contemporaneous controls first. [The Chu analysis](../validation/reference/README.md) shows how excluding incomplete pairs can reverse an electrical threshold comparison. The individual recordings cannot be linked to the illustrated eyes from the public figures.

[66 selected records](../validation/Evidence.md) include overlaps and controls. None supplied a direct independent test here. [Four specific leads](../validation/leads/README.md) remain unresolved for Q1, three for Q2 and Q3. A one-eye exception can qualify an absolute sentence. A group estimate or biological explanation would require further evidence.

## Local checks

The [current replay](../validation/leads/Verification.md) includes the new graph and schedule, evidence and profile checks, plus the earlier [eight review commands](review_checks.py). Run `python -B -S parallel/kit_check.py PATH` to check a separate extracted kit. The 166-command core verification remains separate.
