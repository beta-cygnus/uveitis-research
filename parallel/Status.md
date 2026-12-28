# Bristol status and next decision

**The 57 research tasks and eight release checks are complete.** The three external validation questions remain open. [Download the corrected reviewer kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation.1/Bristol-Review-Kit.zip) or see [what passed](../validation/Verification.md).

**All four available agent roles contributed.** The lead coordinated integration, timed the public software and checked the release. Independent work covered source verification and forecast arithmetic, the dependency schedule and handoff costs, and the lab form and eye-pair calculations. [Current status](../TASKS.md) · [Register](../tasks.csv) · [Graph](../Current.svg) · [Individual updates](../UPDATES.md)

## What can run in parallel?

| Work | Evidence | Decision |
|---|---|---|
| 57 research and 8 release tasks | [Seven verified schedules](Combined.md) have minimum lengths 65, 34, 24 and 20 steps with 1, 2, 3 and 4 interchangeable agents. The dependency chain is 20. | With equal durations and no overhead, four reach the minimum. The modeled speedup is 65/20 = 3.25× and the capacity used is 81.25%. |
| Specialist assignments | [Keeping the owners](owners/README.md) takes 22 steps including release checks. Both timing assignments can move to one qualified specialist for 20 if transfers cost nothing. [Nine schedules with setup](Cost.md) test that assumption. | With one extra recipient step per transfer, move just one for 21. With one lead step per transfer too, keep the assignments. Avoid duplicate reviews that cannot change a decision. |
| Released verification software | [166-command test](release/Results.md) measured 72.14, 39.10, 26.30 and 20.51 s. Four workers with the staggered browser schedule won every block. | Use four local workers here. Observed speedup was 3.52×. The previously fitted Amdahl fraction missed the four-worker time by +41.10%. The fresh fit missed it by +10.10%. Use observed times for planning. |

The 40 older completed entries are outside the 65-task scheduling calculation. The three questions below need original evidence and are excluded. The observed time is for checking the code. We have no matched serial run of research work. More workers cannot remove a dependency or supply an absent eye key.

## Three evidence questions remain open

**Start with one report whose wording might change.** An authorized site can work locally with the [compact form](../Review-plan.md) and [offline demonstration](../Review.md). The original grades, field comparisons and recording quality can be checked independently against the same experiment. An eye, side or date that cannot be verified must stay unlinked. Use the complete original roster for denominators. Keep all raw records on site.

1. **Q1 · Same-eye changes.** Retrieve the original animal, side, date and separate inflammation and structural components. An unchanged group mean cannot answer a claim about every eye. [Constructed Bristol examples](../validation/ward/alt/README.md) preserve all paired totals and both structural histograms while zero through four of four tied totals can conceal rises. Those are hypothetical allocations.
2. **Q2 · Visibility.** Confirm full field coverage, independent visibility and two masked readings. [Improved visibility](../window/Visibility.md) can explain a new appearance. Reappearance alone cannot date injury. Recheck images only if this could change the report.
3. **Q3 · Function.** Use comparable, accepted same-eye electroretinograms at both visits. Count singleton records and check contemporaneous controls first. [The Chu analysis](../validation/reference/README.md) shows how excluding incomplete pairs can reverse an electrical threshold comparison. The individual recordings cannot be linked to the illustrated eyes from the public figures.

[62 selected records](../validation/Evidence.md) include overlaps and controls. None supplied a direct independent test here. [Four specific leads](../validation/Rechecks.md) remain unresolved for Q1, three for Q2 and Q3. A one-eye exception can qualify an absolute sentence. A group estimate or biological explanation would require further evidence.

## Local checks

The [original 166-command suite](../validation/Verification.md) stays separate from the new [eight supplemental commands](review_checks.py). Run `python -B -S parallel/review_checks.py` from the project root. It also checks the current graph against the register. Add `--kit PATH` to check a separate extracted reviewer kit. The supplemental checks use the Python standard library, read saved benchmarks and require no new timing run or download.
