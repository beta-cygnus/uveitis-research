# Research updates

Each entry describes a meaningful research change. See the [commit history](https://github.com/beta-cygnus/uveitis-research/commits/main/) for exact file versions. Dates are UTC. This is an independent analysis of public work.

## 30 December 2026 · Check the critical paths and time 43 independent checks

[Four workers](validation/retrospective/Schedule.md) brought median runtime from 4.816 to 1.475 seconds over 32 measured runs. Output hashes matched. The two-point Amdahl model failed, underpredicting the four-worker time by 21.15%. The [research graph](Retrospective.svg) has two seven-task critical paths and an ideal four-worker schedule of seven slots. Research discovery was not timed serially. [Register](TASKS.md) includes the three outstanding external decisions.

## 30 December 2026 · Check whether the same recording history can fit all three dates

[The Oxford sensitivity analysis](validation/retrospective/grades/orlans/ThreeDates.md) tests 294 eye, strength and date comparisons together. One common history fails under a maximum scale ratio of 1.10. Two histories assigned after seeing each mouse's responses yield agreement at 1.054. This is a constructive sensitivity check with no recorded gain change inferred. We also checked [Ail’s article and combined supplement](validation/retrospective/nhpcheck/README.md) for separately countable vector marks and clarified that every returning Kiel eye was below day 10 **at day 18**. [Verification runner](validation/retrospective/runtime/replay.py) and [test suite](validation/retrospective/runtime/test_replay.py) freeze the 43-command queue before timing.

## 30 December 2026 · Test the visit, failed measurements and a third electrical time point

The [offline review](Review.html) adds Kiel EAU with two reference dates, whole-mouse exclusions and both failure rules. [All eight returning eyes](validation/retrospective/kiel/Contrast.md) contribute to the median change limits. Failed tests can leave the day 13 direction unresolved. Corrected rounding of one earlier-reference [omission endpoint](validation/retrospective/kiel/Behavior.md) from −0.0869 to −0.0868 cpd. In a different [49-eye mouse archive](validation/retrospective/grades/orlans/Trajectory.md), four eyes show shorter-interval b-wave and peak disagreement despite agreement from month 1 to 6. The Shayan [week-10 chart model](validation/retrospective/directcheck/Radius.md) admits a reversal at about 2.203 pixels. This is conditional on the chosen SEM and axis model. [Three external requirements](validation/retrospective/Evidence.md) remain open. [Parallel replay protocol](validation/retrospective/TimingPlan.md).

## 30 December 2026 · Tighten Shayan limits and separate accepted recordings

[Printed group means](validation/retrospective/directcheck/Anchored.md) raise the week-12 lower bound after excluding one possible Reg mouse from +1.60 to +12.40 µV at four pixels. With one hypothetical omission per group the [week-10 bound](validation/retrospective/directcheck/Sharp.md) depends on the reported errors. No actual mouse was identified. The [search register](validation/retrospective/Search.md) separates 213 identifiers from retrieved tables, including 16 eyes with recorded vitreous cells despite zero haze. The [offline review](Review.html) now separates trace acceptance, both signal directions and group-specific comparisons. [Four independent checks](validation/retrospective/tool/Guards.md) cover sign changes from selection and pooling. The three external questions remain open.

## 30 December 2026 · One independent autoimmune series with 147 eye-visits

Matched the [Kiel appendix](validation/retrospective/kiel/README.md) by mouse, side and visit. In the eight returning eyes the [day-18 acuity comparison](validation/retrospective/kiel/Behavior.md) changes direction when the reference switches from day 13 to day 10. Four eyes gaining measurable contrast change the group median. Only two eyes have numeric contrast at both late visits. The [OCT counts](validation/retrospective/kiel/OCT.md) and [8,400 late assignments](validation/retrospective/kiel/Sensitivity.md) explain why an apparent three-way link depends on inconsistent source tables. No electrical response, independent injury or masked visibility series can be recovered from these rows. External validation stays at 0/3.

## 30 December 2026 · An offline paired-eye review with three real archive checks

[Download the worksheet](https://raw.githubusercontent.com/beta-cygnus/uveitis-research/main/Review.html) and [open the walkthrough](validation/retrospective/Use.md). The Oxford example shows a [small sign change when image eligibility changes](validation/retrospective/grades/sourd/Selection.md) that is unstable across repeats. Calculations reproduced the [Melbourne subsets](validation/retrospective/Coverage.md) and [macaque matched results](validation/retrospective/foci/Matched.md). Four widths and all nine source settings passed browser tests, with [880 extended comparisons](validation/retrospective/tool/qa.cjs), four hand examples and 20 rejected inputs. No server is required.

In a [second Oxford archive](validation/retrospective/grades/orlans/README.md), b and estimated peak went in the same direction in 62/62 DA10 mouse eyes. Under a common roster at least 48 of 60 electrical declines coincide with thinning after accounting for ambiguous zeros and rounding. With no roster constraint the lower bound is zero. The [MUST reading-center evidence](validation/retrospective/quality/README.md) shows why eligibility must be specific to the feature.

## 30 December 2026 · New paired evidence from Oxford and from 24 macaque eyes

[Sourd et al. reanalysis](validation/retrospective/grades/sourd/README.md) identifies a DA10 b-wave fall with a higher calculated peak in both eyes of one of two primates. The [24 plotting panels](validation/retrospective/grades/sourd/Markers.md) support the trough reference. A [test allowing separate eye and response multipliers](validation/retrospective/grades/sourd/Ratios.md) survives all displayed repeat choices. A week-10 eye-level measurement cannot establish function at the week-12 focal atrophy finding. A coauthor is on the [Bristol–Oxford award](https://www.fightforsight.org.uk/news/research/2026-resvrn2603-coplandxuedick/). This independent work uses only the published sources.

In a [different series](validation/retrospective/foci/README.md), 8 of 13 eyes with fewer foci and 6 of 11 others had a thinner outer nuclear layer. [Matching within animal](validation/retrospective/foci/Matched.md) gives 6/11 on each side. Foci and thickness remain proxies. Also checked [two equipment comparisons](validation/retrospective/erg/Rosenberg.md) and [unlinked grade and ERG plots](validation/retrospective/ratio/README.md). There is still no direct external replication.

## 30 December 2026 · A real scale comparison in twelve paired right eyes

The same-eye [comparison of dark and light responses](validation/retrospective/Animal.md) changes order in 8 of 12 animals at one or more recorded steps when expressed relative to baseline. These are observations from an adjacent ocular safety study. [Two human VKH panels](validation/retrospective/erg/VKH.md) expose a separate risk of substituting example graphs for source rows. New checks cover [Oxford grading references](validation/retrospective/grades/Oxford.md), [unconfirmed attendance in a primate cohort](validation/retrospective/grades/NHP.md), [previously obscured lesions](validation/retrospective/visibility/README.md) and [selective field loss](validation/retrospective/regional/README.md). No evidence requirement has been relaxed.

## 30 December 2026 · A direct Shayan comparison with and without bilateral pairs

The [dark minus light contrast](validation/retrospective/Adaptation.md) is about +80.6 and +60.4 µV at weeks 8 and 12. Both signs persist at the selected pixel allowances and after any [one hypothetical mouse omission](validation/retrospective/Influence.md). With one omitted in **each** group there are [explicit reversing assignments](validation/retrospective/directcheck/README.md) within two pixels at both weeks. The study reports no exclusions. Individual mouse labels are unknown. One cage per group still limits interpretation. [Linked data records](validation/retrospective/shayan/Links.md) do not supply the missing labels.

## 30 December 2026 · Compare the original uveitis observations and the ERG inclusion rules

A [direct publisher check](validation/retrospective/shayan/Figures.md) confirms the two Shayan figure means that differ from the NIH manuscript. The original eye roster remains unavailable. In an [independent longitudinal uveitis archive](validation/retrospective/grades/README.md), a baseline fellow eye reverses seven of 35 change directions when deliberately used as a substitute. In another series, six of 21 [fully negative opacity and cell records](validation/retrospective/Visibility.md) with a leakage result had recorded leakage.

For a [two-group paired ERG comparison](validation/retrospective/erg/README.md), the [contrast changes direction by OCT completeness](validation/retrospective/Coverage.md). These datasets test different questions. The 32 electrical pairs come from a separate intraday study in Parkinson's disease and controls. No individual observations are included. The three preclinical requirements stay open.

## 30 December 2026 · Read the Shayan supplement and verify the assignment unit

The three-page [publisher attachment](validation/retrospective/shayan/README.md) contains two supplementary figures. No eye roster or waveform table is present. The author manuscript explicitly describes [one randomized cage per diet](validation/retrospective/Assignment.md). Eye-level records can inform measurement comparisons, but they cannot separate the two cages from diet. The authors acknowledge this limit.

The [retrospective plan](validation/retrospective/Plan.md) tests the dark versus light b-wave contrast directly and sets the limits for comparisons in other sources. [Current tasks](TASKS.md) preserve the original three external requirements. No lab contact or data transfer is involved.

## 30 December 2026 · Bound the remaining four-worker scheduling gain

The [work bound](validation/next/limits/ReleaseTiming.md#how-much-more-could-ordering-alone-save) leaves under 0.20 seconds inside the driver in each priority run if recorded job lengths stay fixed. This is less than 0.8% of driver time. The [task register](TASKS.md) now assigns separate roles for the roster, grading, field review and ERG checks if a suitable independent archive appears. All three evidence questions remain open. The released software and its measurements are unchanged.

## 30 December 2026 · Publish the Bristol archive review and verify all eight downloads

The [Bristol lab kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Bristol-Wave-Kit.zip) and [full research archive](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Bristol-Wave-Research.zip) are available in the [public release](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.30-waves). The [receipt](validation/next/limits/Release.md) records every digest, the two extracted archives, nine regression batches and 81 current commands. Both worksheets ran offline from the downloaded kit. Start with the [fictional records](START-WAVES.md). The [three same-eye evidence requirements](TASKS.md) remain open.

## 30 December 2026 · Synchronize earlier diagrams with the current evidence criteria

Two historical diagram checks caught stale descriptions after the three external criteria were clarified. Regenerating [Leads](Leads.svg) and [Mouse](Mouse.svg) changed only the three accessible titles in each chart. All coordinates, labels, dependencies and results are unchanged. The [current graph](Limits.svg) and [record of open evidence](TASKS.md) agree.

## 30 December 2026 · Verify the public candidate and close the 19-task schedule

All 1,209 files in the [anonymous download](validation/next/limits/Release.md) matched the Git snapshot. All 81 combined commands passed from the downloaded source. The [timing record](validation/next/limits/ReleaseTiming.md) reproduces the reported comparisons from 1,125 command durations. The [graph](Limits.svg) and [register](tasks.csv) close 19 project tasks and retain three external questions. No new same-eye evidence was obtained in the download check.

## 30 December 2026 · Test peak errors and measure the four-worker queue

The offline [Peak worksheet](Peak.html) checks one follow-up. Reassign two right eyes in the [fictional example](validation/next/limits/Example.md) and the required per-animal peak allowance moves from 1.76 to 3.95 µV with identical group means. The [independent proof](validation/next/limits/third/fouraudit/README.md) and [worksheet checks](validation/next/limits/threshold/README.md) test the calculation and its assumptions. These examples supply no missing measurements. All three [external evidence requirements](TASKS.md) remain open.

For [75 fixed checks](validation/next/limits/ReleaseTiming.md), 15 measured runs give median times of 73.21 seconds with one worker and 24.66 with four. Starting long tasks earlier saved 16.5% compared with the original four-worker order. The [19-task dependency graph](Limits.svg) describes a separate scheduling problem. The [full 81-check run](validation/next/limits/Checks.md) includes six later checks. The last task is to verify a public download.

## 30 December 2026 · Close the numerical review and fix the workload for the release check

The complete [75-command verification](validation/next/limits/Checks.md) passed locally. With a fixed gain per mouse and a net shift limit of 20 µV, [one hypothetical allocation](validation/next/limits/third/Edge.md) of mice with nonnegative peaks survives the first chart reading at the four-pixel tolerance and G = 1.15. None survives the second, even allowing signed peaks. This is a sensitivity result. The [accepted trial list](validation/next/limits/third/peakmarks/README.md) matters when examining a separate source of peak error.

**18 of 19 tasks complete.** The [expanded timing plan](validation/next/limits/ReleaseTimingPlan.md) fixes the work, comparison and reporting criteria before the timed rounds. Release verification remains. The [three external questions](validation/PLAN.md) remain independent of software completion.

## 30 December 2026 · Bound peak error with both recorded control eyes

[A new sensitivity test](validation/next/limits/third/Peak.md) uses 120 real control eye measurements as hypothetical starts for 6,070,680 assignments. With G = 1.10 and four-pixel chart allowance, a separate peak error of 3 µV per recording still leaves a positive week-8 contrast. Around 3.15 µV a constructed example fits both waves at two visits, with trough errors allowed separately at baseline and follow-up. This differs from the previous net-shift limit. No transferable error measurement is available.

[All 1,024 control side orientations](validation/next/limits/third/Paired.md) preserve the two-visit examples for reading 1. Requiring [simultaneous agreement between transcriptions](validation/next/limits/third/fouraudit/README.md) changes the answer. The [current software replay](validation/next/limits/Checks.md) passed 72 checks. Numerical review continues on the narrow positive-peak case. All three external questions remain open.

## 30 December 2026 · Prepare the offline Bristol review and check all three views

The [lab guide](START-WAVES.md), [decision summary](validation/next/limits/README.md) and [replay instructions](validation/next/limits/Checks.md) now cover the three worksheet views together. The browser check covers 144 layouts and verifies that reloading replaces entries in all three views. The local Clear action affects only one view. The [task list](TASKS.md) keeps the four-pixel Mdx sensitivity question under numerical verification. It has no bearing on the separate need for external eye records.

## 30 December 2026 · Publish the four-group comparison and the timing experiment

The [offline worksheet](Waves.html) now checks a [four-group interaction](validation/next/limits/Background.md) using original comparators. Three fictional examples keep the observed cohort difference at −20 µV yet give interactions of zero, −20 or +20 µV. The [Bristol relevance review](validation/next/limits/bristol/Decision.md) finds a plausible use, with no confirmation of data access. A [new expert-grading lead](validation/next/limits/recheck/Near.md) lacks a verified per-eye feature sheet. External closure remains 0/3.

The [56-command timing experiment](validation/next/limits/Queue.md) measured 57.80 s on one slot and 18.51 s on four, a 3.12× speedup. One shared queue saved 20.6% relative to separate worker pools. Amdahl’s two-point prediction was 42.5% high at four slots. Three-pixel chart stress still excludes fixed per-mouse gains across the full brighter control family under the [specified conditions](validation/next/limits/third/README.md). At least one hypothetical mouse would require a [change in reciprocal gain](validation/next/limits/third/Movement.md) of 0.00928 or more at two pixels and 0.00104 or more at three. No original mouse calibration is known.

## 30 December 2026 · Add the third visit and check how much the identity assumptions matter

[Week 10](validation/next/limits/third/README.md) still permits both hypothetical rosters when gains can change by date. Holding each mouse's gain fixed across the earlier and later visits excludes the selected chart examples. With G ≤ 1.15 and a two-pixel allowance, the exclusion covers the full brighter control family. The four-pixel test across all Mdx assignments remains inconclusive.

In [independent rat reports](validation/next/limits/intraday/Matching.md) even hiding every key still forces earlier b marks in at least seven eyes if all ten repeat. The [one-page discussion note](Waves.pdf) and [four-cell evaluation plan](validation/next/limits/BackgroundPlan.md) focus on what an existing archive could answer. No decision about therapy or animal work is proposed.

## 30 December 2026 · Use the eye-level records before averaging

[Individual eyes](validation/next/limits/Eyes.md) in [Waves.html](Waves.html) now tests whether a gain shared across both groups, within groups, within animals or only within eyes can fit both waves. An independent solver matched 856 decisions on fictional data. [A more restrictive Shayan construction](validation/next/limits/mixedwitness/Dots.md) also matches the dots and SEM caps within four pixels. One cap is within 0.023 pixel of that limit.

[Independent paired recordings](validation/next/limits/intraday/README.md) include 17 human control ERG pairs with 13 same-eye OCT matches and rat recordings with several possible inclusion rules. Neither establishes a Shayan gain limit. The [next benchmark](validation/next/limits/QueuePlan.md) expands the speed check to 56 replay commands. The three external questions remain open.

## 30 December 2026 · An assumption reverses the 20 µV result

With hypothetical brighter control starting values, [one gain per group](validation/next/limits/Population.md) excluded every assignment at 20 µV. [Allowing gains to vary by mouse](validation/next/limits/mixing/README.md) permits an exact example at G = 1.15 with the **same gain per mouse at both follow-ups** and a maximum added shift of 18.60 µV or less. It matches the group means only. A more restrictive [distance scenario](validation/next/limits/distances/README.md) and 3.8-pixel chart allowance also admit a fit. Across the original 6,070,680 brighter assignments, at least 7.65 µV is still necessary under the stated limits at G = 1.15. These are stress tests with no measured cap for the original animals.

The practical decision is to preserve individual waveforms, sides and animal weights. The three external validation questions remain open.

## 30 December 2026 · Test the assumption of one gain per group

The [follow-up checks](validation/next/limits/MixingPlan.md) ask whether averaging can make an apparent trough shift out of differences in gain between eyes. Numerical verification and the Bristol review are running in parallel. All three external questions remain open.

## 30 December 2026 · Offline ERG review and the owner bottleneck

The [worksheet](Waves.html) checks a paired a- and b-wave comparison from eight group means. [Start with the counterexample](validation/next/limits/handoff/README.md). Gain differences between eyes produce a 4 µV minimum in the group model with no actual trough shift. A [second source check](validation/next/limits/recheck/Standalone.md) rules out using another workbook to calibrate trough errors. All three independent validation questions remain open.

The [updated graph](Limits.svg) tracks 16 of 19 tasks complete with 36 dependencies. The [independent schedule check](validation/next/limits/speedreview/README.md) shows why a fourth slot saves one of eight equal stages only if a task is delegated. The [four-worker 3.59× speedup](validation/next/limits/Batch.md) belongs to the checked computation. Agent wall-time improvement is unknown.

## 30 December 2026 · Speed up all 6,070,680 control assignments and challenge the result

[Revised timing](validation/next/limits/Batch.md) · [Joint control results](validation/next/limits/Population.md) · [Independent proof](validation/next/limits/popreview/README.md) · [Current graph](Limits.svg). Four workers achieved 3.59× on the revised replay. At G=1.15 and a net 20 µV allowance, zero assignments at the brighter setting and 222,350 at the adjacent setting fit both weeks using the first nominal chart reading. The [time restriction](validation/next/limits/drift/README.md) is sensitive to chart precision. The [latest source checks](validation/next/limits/recheck/README.md) found no direct closure. Retain the original eye keys and the status of zero entries.

## 30 December 2026 · Prove the four-slot schedule and test a Bristol ERG example

[Current graph](Limits.svg) · [Task list](TASKS.md) · [Audit and timings](validation/next/limits/Schedule.md). Four slots attain seven equal-duration stages. A local rerun was 2.96× faster with four reused workers. [Ou et al. worked example](validation/next/limits/clinic/README.md) shows how an earlier record could constrain a recording explanation in diabetic retina. [Signed peak check](validation/next/limits/sign/README.md) shows why the level at which gain can vary matters. [Population timing plan](validation/next/limits/BatchPlan.md) covers the new two-wave calculation.

## 30 December 2026 · Carry one reference through both Shayan follow-ups

[The joint test](validation/next/limits/Joint.md) asks whether one recording gain for both waves can remove a difference in mean changes. In a selected control split at week 12, separate checks all pass at G=1.15 while the shared fit requires 40.58 µV of net trough allowance. Across both dates the answer depends on chart reading and starting levels. The [Bristol scan review](validation/next/limits/fit/README.md) gives a reason to verify the original field selection before any reread. [Next test on all control splits](validation/next/limits/PopulationPlan.md) · [Live task graph](TASKS.md). Three external questions remain open.

## 28 December 2026 · Test recording changes against real voltage scales

The [independent control stress](validation/next/limits/Bounds.md) checks 6,070,680 ordered group assignments twice. With G=1.10, different gains can erase the b-wave difference at both dates in 3,345,785 assignments, and the derived peak difference in none. At G=1.15, almost all two-date peak fits come from one panel. [Repeated recordings](validation/next/limits/repeat/README.md) show why a mathematical shift can fail when a mark must remain at a displayed trough. [Next test](validation/next/limits/JointPlan.md) requires one gain to explain both waves. [Timing plan](validation/next/limits/Timing.md). These are sensitivity calculations. The three external tests still need same-eye observations.

## 28 December 2026 · Test the reported Shayan group comparison

After subtracting the a-wave change, the [peak change difference](validation/next/limits/Contrast.md) spans **+81.6 to +96.3 µV** at week 8 and **+68.3 to +82.2 µV** at week 12. This covers chart readings and rounding only. A shared trough shift cannot explain it under complete bilateral weighting with common traces. [Missing-eye stress cases](validation/next/limits/verify/README.md) show why the roster matters. [Independent mouse amplitudes](validation/next/limits/scales/README.md) set up a [gain simulation](validation/next/limits/Stress.md). All three external tests remain open.

## 28 December 2026 · Separate actual marking sensitivity from amplifier drift

[Independent stored signals](validation/next/limits/markers/README.md) show that moving the positive peak alone can imply 7.52–9.16 µV of apparent trough movement. [Gain review](validation/next/limits/Gain.md) distinguishes impedance, electrode position, amplitude ratios and voltage checks. [Newly examined chronic mouse results](validation/next/limits/evidence/README.md) supply seven matched light levels at two times. A 20% summary depends on the chosen level. No linked eye key or new external validation.

## 28 December 2026 · Narrow the Bristol and Shayan decisions

[Practical relevance checkpoint](validation/next/limits/Relevance.md) · [Source check](validation/next/limits/shayan/README.md) · [Analysis plan](validation/next/limits/PLAN.md) · [Current graph](TASKS.md). Existing Bristol work already documents differences in recovery. Quantify whether another archived view changes an original call. For Shayan, test the reported b-wave comparison. A one-pixel difference in reading allowance can reverse a limit inferred from the representative traces, whose eye links are unconfirmed. All three external questions remain open.

## 28 December 2026 · Published the Bristol recording kit and verified the downloads

[Download the 305 KB kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-recording/Bristol-Recording-Kit.zip) or the [full research package](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-recording/Bristol-Recording-Research.zip). All seven [release assets](validation/next/calibration/Release.md) matched on anonymous download. Both manifests and 33 kit payloads and 944 source payloads matched the tagged project. The downloaded copies passed 28 recording checks, 48 archive checks, 48 recording browser layouts and 35 earlier browser layouts. All three independent evidence questions remain open.

## 28 December 2026 · All nine recording tasks completed and reproduced on public source

The [public source replay](validation/next/calibration/Checks.md) verified 943 files and passed the 28 recording commands, 48 archive commands, both earlier suites, 48 recording layouts and 35 archive layouts. A second mathematical implementation agreed on 834 decisions, 1,056 fixed-input settings and 80 peak and input combinations. The [task graph](Calibration.svg) now shows nine of nine follow-up tasks complete, after twenty archive tasks. The three evidence requirements remain external. The [lab note](Calibration.pdf) and [recording check](RECORDINGS.md) summarize what existing records could change.

## 28 December 2026 · An offline laboratory check with one starting profile per eye

[Calibration.html](Calibration.html) now contains four views. Use the [one-page note](Calibration.pdf) and [quick guide](RECORDINGS.md) to inspect Shayan, test the paired right-eye profiles, compare the effective input ranges and try a fictional three-visit conflict. A coded file can be checked entirely on site. The program does not upload or save local records. A [direct independent solver](validation/next/calibration/records/LP.md) agreed on 834 software checks. All 28 recording commands and 48 browser layouts passed locally, including invalid imports and cancellation. Eight of nine follow-up tasks are complete. Reproducing the public package is next.

## 28 December 2026 · A movable trough removes the apparent direction of the light change

B416 is the one minipig right eye with paired ERGs and recorded atrophy plus inflammatory cells at endpoint. Under a 1.10 gain cap, 10% per-value allowance and slope limit 1, the [compatible input interval](validation/next/calibration/bridge/Inputs.md) expands from 0.459–0.957 with no shift to 0.388–2.614 with a shift bound of 84151/9900 µV. Any unchanged or brighter fit requires at least 5.06 µV of variation across strengths. This is a sensitivity result outside uveitis. At a 10 µV limit, [five of eleven eyes](validation/next/calibration/bridge/Unchanged.md) allow unchanged input, up from two. Independent programs checked all 1,056 fixed-input settings and 80 selected peak/ratio combinations. The original explorer now makes its zero-offset assumption explicit. A [further workbook check](validation/next/calibration/Screen.md) found pooled mouse eyes and no eligible longitudinal eye key.

## 28 December 2026 · Check all follow-ups against one baseline in the laboratory

[An offline calculator](validation/next/calibration/records/README.md) now takes coded absolute amplitudes from quality-accepted, matched recordings. The [joint test](validation/next/calibration/records/Joint.md) keeps one starting value per eye, strength and wave over up to three follow-ups. Two [fictional examples](validation/next/calibration/records/Free.md) pass every separate gain-only comparison while the shared baseline can fail. They explain why passing each visit can mislead. [Removing steps](validation/next/calibration/observed/Steps.md) from eleven actual minipig profiles tests which source records change the answer. No Shayan eye identifiers or new quality adjudications were recovered.

## 28 December 2026 · Four workers shorten the checked grid replay to 436 ms

[Four workers](validation/next/calibration/Schedule.md) won all eight comparisons. Relative to one worker the fresh and reused speeds were 2.43× and 3.37×. Amdahl’s ideal was 3.95×. The [updated graph](Calibration.svg) shows the new nine-task extension. In a separate unit-time model the 29 archive and recording tasks require at least 12 stages at four workers. Seven follow-up tasks are complete. The [baseline ratio calculation](validation/next/calibration/Ratios.md) also shows why a barely compatible solution might require unusually large measured ratios.

## 28 December 2026 · Separate common trough errors from changes in the two measured distances

The [negative control](validation/next/calibration/observed/Interpretation.md) shows that common trough motion cancels from the peak-to-reference distance. None of the eleven minipig profiles fits one gain across dark steps with only such motion. The ten compatible cases at 10% need additional freedom. The minimum independent allowances for the printed profiles span roughly 1.41% to 25.32%. These are model requirements. Instrument precision remains unknown.

Five serial [grid calibration passes](validation/next/calibration/forecast.json) predict an ideal four-worker speedup of 3.95×. The [timing plan](validation/next/calibration/TimingPlan.md) fixes the comparison before the parallel runs.

## 28 December 2026 · A missing reference can overturn the three-visit test

The [fixed-baseline analysis](validation/next/calibration/Linked.md) tested 5,376 recording scenarios against the Shayan chart. At a hypothetical 20 µV shared offset limit and 300 µV scaling contribution, Reg-2.3 fits at each date separately but fails across the same ten eyes under the positive a-magnitude convention. [One changed eye or reference](validation/next/calibration/Loss.md) or a small extra allowance can remove that conflict. [Eleven paired minipig right eyes](validation/next/calibration/observed/README.md) provide a separate check of the recording model outside uveitis. The [task list](TASKS.md) marks six of nine follow-up tasks complete. All three biological evidence requirements remain open.

## 28 December 2026 · Verified downloads and a further Shayan question

All eight assets in the [archive release](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-archive) were retrieved anonymously and matched. The [download receipt](validation/next/Verification.md) covers all 861 tracked source files, the review kit and the replay from both ZIPs.

A [follow-up analysis](validation/next/calibration/PLAN.md) tests whether the same initial a- and b-wave magnitudes can be retained across all three Shayan visits when both gain and trough movement are bounded. It also checks the model on paired recordings. The [task list](TASKS.md) separates these nine checks from the shipped 20-task kit.

## 28 December 2026 · Bristol archive kit

[Download the kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/Bristol-Archive-Kit.zip) or just [the offline explorer](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/SameEye.html). The [release candidate](https://github.com/beta-cygnus/uveitis-research/tree/b314d07e9e348a18256f8ac267fd24e86a89d95a) was reproduced from GitHub. [Verification and complete project](validation/next/Verification.md) · [20-task graph](SameEye.svg) · [Evidence still needed](validation/PLAN.md)

The archive pilot can now be tried entirely offline. Use the fictional example before considering a coded local file. The three independent evidence requirements remain open. No institution has endorsed the work or supplied private records.

## 28 December 2026 · Bristol discussion note and verification speed

The [two-page note](SameEye.pdf) and [walkthrough](START-HERE.md) begin with a counterexample from Bristol's own shared volumes. The [six-view explorer](SameEye.html) and [current findings](validation/next/README.md) cover the three unanswered validation questions and four named leads.

A [Shayan pairing check](validation/next/selection/reference/Sharp.md) bounds eye and mouse counts for a specific six-in-band example. Published mouse summaries cannot establish the eye-level reference. [Other mouse recordings](validation/next/selection/reference/Context.md) did not justify importing a baseline limit.

The new [48-command replay](validation/next/Checks.md) passed six timed runs. The ratio of elapsed medians was [2.805×](validation/next/parallel/Batch.md) at four jobs. The [updated schedule](TASKS.md) has 19 of 20 research tasks complete. Public packaging and independent download verification remain.

## 28 December 2026 · Try the same-eye checks locally

Open [SameEye.html](SameEye.html) locally. Its [six views](validation/next/tool/README.md) include a Shayan selection check, detection scenarios, Bristol scan coverage, real repeat ERGs, an editable input and gain model, and a [coded review form](validation/next/pilot/README.md) with a fictional example. Browser and command-line review calculations agreed on 104 test reports and 80 rejections.

The [Bristol decision](validation/next/Impact.md) now prioritizes days 21 and 35 for the disappearance question if matched scans exist. The thesis illustrates different eyes. The earlier day 14 to 21 exercise asks a different question. Stop if the original reviewers already integrated these views.

## 28 December 2026 · Three assumptions that change the answer

The [Shayan reference check](validation/next/selection/reference/README.md) preserves every plotted change in two hypothetical constructions. A 3/6 count of in-band records down from their own baseline at two visits becomes 0/6 under a different reference. This is a sensitivity check, with no evidence the authors used that alternative.

In the [Bristol archive](validation/next/planes/README.md), four of ten central increases surviving removal of any matched plane ran opposite to the sum across 18 other sampled positions. In [minipig ERGs](validation/next/pig/session/README.md), nine of eleven eye profiles fit individually but at most six fit a gain shared within each date pair at 10% tolerance and a log-slope limit of one. Calendar dates are a proxy. Both checks limit inference from incomplete records.

The [graph](SameEye.svg) now includes four additional dependencies for the linked data and benchmark. The [verified seven-stage optimum](validation/next/parallel/Schedule.md) is unchanged.

## 28 December 2026 · What keeping the eye key changes

The [current graph](SameEye.svg) has 17 of 20 tasks complete. [Four workers](validation/next/parallel/README.md) reached 3.11× with reuse and 1.49× with startup, against 3.79× ideal across the same 660 numerical settings. The [schedule proof](validation/next/parallel/Schedule.md) separately gives seven equal stages.

The [78-record review](validation/Evidence.md) and [new searches](validation/next/Search.md) leave three validation questions open. Hiding [real eye identifiers](validation/next/linkage/README.md) can preserve a total while replacing every flagged observation. The [light-shift result](validation/next/pig/smooth/README.md) in one minipig changes when allowable gain increases from 1.10 to 1.15. These controls motivate a [Bristol archive pilot](validation/next/Impact.md). No new animal work is needed.

## 28 December 2026 · Four mouse eye records and a test of input changes

[Gutowski’s four right eyes](validation/next/eyes/README.md) bring the inflammation comparison into an actual EAU table. The one numeric pair without a consolidation flag rose from 4 to 62 visible cells per scan. With constant burden and comparable sampling, [detection alone](validation/next/eyes/Detection.md) would have to rise 15.5-fold. [Changing one scan position](validation/next/eyes/Evidence.md) could still produce that average. The early structural grades and ERGs are missing. A [separate veterinary series](validation/next/equine/README.md) warns against selecting records by clinical recurrence alone.

[The paired preclinical simulations](validation/next/pig/README.md) verify 420 minimum tolerances against a second calculation. On the stronger steps in 11 minipig right eyes, nine fit shared light and gain changes at ±10%. The count rises to ten with an exploratory voltage reference. The eye with terminal atrophy and retinal inflammatory cells can fit the common-gain model exactly. A good fit cannot exclude a tissue finding. [New continuous sensitivity question](validation/next/pig/smooth/PLAN.md) · [Parallel schedule](validation/next/parallel/Schedule.md)

## 28 December 2026 · When selecting eyes by thickness or by a single electrical cutoff can fail

With a common ten-eye roster, both marker readings and a two-pixel allowance, a [5 µm thickness screen](validation/next/selection/README.md) in the first Shayan series would omit at least two eyes with dark b-wave losses at both weeks 8 and 12. At least one is down by 50 µV at both visits. A third pixel removes the magnitude guarantee. In the other series no positive minimum follows.

A [same-eye perturbation](validation/next/repeat/README.md) created only 4–7 additional flags among 25 rat repeats after an imposed 20% reduction. A [separate public archive](validation/next/pig/Source.md) supplies 12 longitudinal right-eye ERG records and three same-side terminal tissue scores. [Trace checks](validation/next/pig/audit/README.md) flag two of the dark profiles. These are measurement tests in other settings. All three [external questions](validation/PLAN.md) remain open.

## 28 December 2026 · A shared voltage reference and a real repeat check

[Shayan's dark waves](validation/next/shayan/README.md) can be tested for a common reference error. With common traces, ten eyes per display, a positive a-wave magnitude and ±2 pixels, the first week-8 panel requires at least eight falls and one rise in peak relative to baseline. A moving trough alone cannot produce that pattern. Absolute values and trace acceptance are still missing. [Zhang](validation/next/zhang/README.md), [Crabtree and Harvard](validation/next/repositories/README.md) remain unresolved. A second rat summary confirms the interpretation of 36 bars while leaving side ambiguous.

[Independent rat repeats](validation/next/tang/README.md) put the 20% screen in context. At ±3 pixels, 4–6 of 25 ordinary left-eye repeats already cross it for a dark b-wave. The [new analysis](validation/next/pig/PLAN.md) adds a separate real minipig series to the [task graph](TASKS.md). Neither comparison qualifies as uveitis validation.

## 28 December 2026 · Shayan and independent repeat measurements

The [new analysis plan](validation/next/PLAN.md) asks whether setting aside eyes with near-baseline thickness could hide repeated electrical changes. Four [work streams](TASKS.md) are checking the data trail, duplicate reports and same-eye controls. All three direct validation questions remain open. The plan separates observations from imposed changes and requires comparison against unaltered repeats.

## 28 December 2026 · Publish and verify the combined Bristol kit

[Download the 158 KB kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Bristol-Same-Eye-Kit.zip) and open **Mouse.html**. All seven assets were checked anonymously. The [full archive](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Bristol-Same-Eye.zip) matched all 699 tagged files and passed 166 core and 42 supplemental commands. The kit’s 19 files matched the same source, and the two-visit review passed with and without ERG records. Both archives include a checksum manifest. [Verification details](validation/profiles/mouse/Checks.md) · [Current graph](Mouse.svg) · [Remaining evidence](validation/leads/README.md)

The measured contribution is a way to challenge interpretation on an existing archive. The matched single-pair comparison showed no additional detections from the full profile in the primary mouse example. No independent uveitis trajectory has been validated.

## 28 December 2026 · Complete the 23-task graph and measure parallel overhead in the mouse check

The [schedule proof](validation/profiles/mouse/Timing.md) verifies 23, 14, 11 and 9 stages with one through four interchangeable workers. The critical chain reaches nine with four. Durations are equal in this calculation. The [graph](Mouse.svg) also reports the two separate measurement trials.

Across 18 fresh [mouse batches](validation/profiles/mouse/times.json), median times were 126.44, 275.71 and 239.46 ms with one, two and four workers. One won every round. The fitted Amdahl fraction exceeded one and the four-worker forecast missed by 46.31%. Regenerate these small tables serially. Use parallel workers for independent tasks and the larger verification queue. [The 42-command replay](validation/profiles/mouse/Checks.md) passed locally. The [demonstration](START-HERE.md) reads saved counts. All three independent evidence questions remain open.

## 28 December 2026 · Publish the interactive mouse control and set the regeneration benchmark

[Mouse.html](https://raw.githubusercontent.com/beta-cygnus/uveitis-research/main/Mouse.html) shows how counts change with the simulated reduction, error allowance and permitted direction of effective input. A [separate browser calculation](validation/profiles/mouse/browser_check.cjs) agreed on 9,600 displayed counts across 800 settings at four error allowances. The presets also passed at four widths without network access. The page runs locally with aggregate counts only.

The [updated 23-task graph](Mouse.svg) covers the 16 profile tasks and seven mouse follow-up tasks. The [new timing plan](validation/profiles/mouse/Timing-plan.md) specifies 18 fresh calculations to test whether parallel regeneration saves time. The three external questions remain open.

## 28 December 2026 · Separate a threshold effect from a true contribution of multiple strengths

The [matched rule](validation/profiles/mouse/Threshold.md) identifies the same 45 eyes as the lower-split profile at 10% error. All 18 flags beyond the prespecified single-peak count come from relaxing the cutoff to a drop strictly greater than 2/11. [Keeping the same 108 eyes](validation/profiles/mouse/Stability.md) across every tested tolerance gives 35 versus zero detections at 10%.

In a [post hoc 75% stress](validation/profiles/mouse/Frontier.md), 37 of 45 lower-split flags vanished when the model could reverse input direction. They came from 26 mice. Fifteen other eyes became newly flagged. With direction fixed to same or higher input, 119 of 119 eyes excluded an unchanged scale. The two disjoint fit intervals explain how a larger signal change can escape the test. This establishes an interpretive limit in the control calculation.

## 28 December 2026 · Test a known digital reduction on five-level mouse b-wave profiles

The [mouse control comparison](validation/profiles/mouse/README.md) uses 120 eyes in 60 current controls, with six older controls kept separate. The nominal order was compatible with 119 of 120 eyes at 10% tolerance. Reducing alternating peaks by a quarter ruled out an unchanged scale in 45/119 on the lower split and 0/119 on the upper split when input could move either way. Different peaks were reduced in the two splits. The older panel did not reproduce the direction of that difference.

Two exact implementations agreed on the [planned tests](validation/profiles/mouse/PLAN.md). A post hoc check with the same tolerance flagged the identical 45 eyes using a single pair. The apparent advantage over a 20% threshold does not establish better sensitivity. [Source checks](validation/profiles/mouse/Source.md) cover both sides and the original workbook labels. There are no uveitis outcomes or longitudinal records in this control.

## 28 December 2026 · Fix the independent mouse transfer test before computing outcomes

The [new comparison](validation/profiles/mouse/PLAN.md) uses an existing [mouse control archive](outside/README.md), with all four current panels and a separate older panel. It tests direction at known nominal strength labels and whether a simulated 25% scale reduction can escape detection. Data layout and earlier side results are already known. The [task graph](TASKS.md) shows four parallel checks before the comparison. This is an assay challenge, without repeated visits or uveitis outcomes.

## 28 December 2026 · Verify all six public downloads and replay both suites from the release

[Bristol-Optics-Kit.zip](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-profiles/Bristol-Optics-Kit.zip) contains 17 files plus a manifest. All 669 files in the [full archive](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-profiles/Bristol-Optics.zip) and all 17 in the kit matched the tagged source. The downloaded project passed all 166 core commands and all 31 current commands. [Verification and digests](validation/leads/Verification.md) include the offline checks with and without electrical recordings. No additional animal records were released or obtained.

## 28 December 2026 · Test what a Bristol group curve can show and complete the 16-task schedule

In a [Bristol-linked 18-hour ERG plot](validation/leads/chu/README.md), all or none of the constructed records in either series can pass the ordering check at the three strongest levels. Both constructions preserve the estimated means and sample SDs. The comparison assumes complete records and 10% tolerance. It cannot identify what happened in the original eyes. [Ward’s earlier work](validation/leads/README.md) already addresses the distinction between inflammatory and structural contributions. Test whether an exception changes the wording of one report.

The [handout](Profiles.pdf), [walkthrough](Profiles.md), [verification commands](validation/leads/Verification.md) and [task graph](Leads.svg) are ready. The [schedule proof](parallel/LeadSchedule.md) shows 16, 9, 6 and 5 equal-length stages at one to four workers. The [timed profile batch](validation/profiles/parallel/README.md) showed 1.224× speedup with four workers. The fitted Amdahl estimate missed the measured time by 45.3%. All 31 new top-level checks passed locally. The 16 tasks are complete. All three external questions still require direct evidence.

## 28 December 2026 · Release the offline profile workbench and test two recorded waves together

[Profile.html](https://raw.githubusercontent.com/beta-cygnus/uveitis-research/main/Profile.html) has three offline views for one wave, two waves and a fictional visibility review. The [walkthrough](Profiles.md) starts with the same peak pairs fitting opposite scale changes. [Two waves together](validation/profiles/coupled/README.md) can expose an incompatibility that fitting each separately misses. [A second calculation](validation/profiles/coupled/Reverse.md) tests the constraints in reverse order. All 972 selection settings, five browser widths, invalid entries and local-only operation passed the [page test](validation/profiles/test-page.cjs).

In the [planned control](validation/profiles/coupled/Rabbit.md), six of ten eyes in five rabbits failed within-visit ordering. Of the four remaining eyes in two animals, three could fit a shared input shift only with separate gains. The next pair of blocks had **zero** such cases. This is a reason to inspect the recordings before interpreting a scale change. The [four-lead decision](validation/leads/README.md) keeps all three independent questions open. [Live task graph](Leads.svg).

## 28 December 2026 · Reject a placeholder endpoint and require observed grades

The two-visit [Python](window/report.py) and [browser](Validation.html) reports now reject a requested endpoint of `NONE` if the recording table contains any data rows. Earlier versions could count an electrical decline if the user and the recording rows both specified that placeholder. Repeat any such analysis with an actual verified endpoint. This did not affect the supplied `DARK_B` examples. An omitted recording file and a header-only file still support image review with no qualified electrical pairs. Both [unit tests](window/test_status.py) and [browser checks](decision/test-report.cjs) cover the distinction.

The [two-visit form](Review-plan.md) and [full-schedule instructions](Longitudinal-plan.md) now spell out what to do with grades filled from other dates. In the full-schedule format a clear or partially visible image with no verified structural reading cannot be represented faithfully. Preserve the roster and stop that comparison.

## 28 December 2026 · Check nominal input direction in two real waves and specify the common-gain test

The [within-block comparison](validation/profiles/direction/README.md) asks whether the model recognises which set of flashes was nominally brighter. At 10% tolerance and fixed gain, the a-wave permits only the nominal direction in 9/9, 10/10 and 10/10 eligible eyes by block. The b-wave already fails within-set ordering in 9/10, 10/10 and 9/10. Removing the weakest pair produces four reverse-only b-wave results in block one. These are reused measurements in five rabbits. No effective light change between visits was measured. The [next comparison](validation/profiles/coupled/PLAN.md) tests whether one common gain and one input shift could account for both waves across visits.

The [register](validation/Evidence.md) now includes 66 selected sources. The four new in-domain records strengthen checks on terminal findings, dependence on the start date, inference from control groups and how missing scores can be filled. The three external questions remain open.

## 28 December 2026 · Replay a joint visibility and ERG simulation through the archive tools

In the [simulated example](validation/profiles/Simulation.md), three matched ERG peaks permit **a 25% smaller response with more effective input or a 40% larger response with less**. The middle peak is unchanged. The [exact sensitivity calculation](validation/profiles/frontier/README.md) shows when a second strength adds information. Our [local batch command](validation/profiles/archive/README.md) separates opposing scale directions, exclusions, eyes and distinct animals, and checks that reference peaks agree with the original report.

Of 4,096 fictional combinations, 1,200 meet the field and reader requirements, 699 also have accepted recordings, and 402 are incompatible with an unchanged scale under both assumed input ranges. Only independently justifying the nondecreasing range supports a downward direction in that comparison. Even retaining [all 32 combinations of votes, field status, loss and acceptance](validation/profiles/selection/README.md), 0–368 of the 1,200 could have a previously hidden finding. These counts describe constructed examples. A [published rule for filling obscured grades from other visits](validation/leads/provenance/README.md) prompted a provenance check on the two-visit review form.

## 28 December 2026 · Test one light shift against two waves and check dates in an independent primate series

In [the Harvard study’s published figure](validation/leads/harvard/README.md), one common horizontal shift fails at the nominal amplitude means. With individual shifts, [four constructive examples](validation/leads/harvard/Heterogeneity.md) preserve both waves’ means and SDs for their respective chart readings. Assuming eight complete units, no vertical change and zero amplitude error, at least three of eight need less than a tenth of the original effective input at the nominal readings. Permitting one-pixel variations already lowers that minimum to two. The shifts are hypothetical. The [registered files](ledger/Harvard.md) still lack verified headers.

[Schalken’s printed tables](validation/leads/primate/README.md) link both eyes of one animal to repeated vitreous grades and terminal central retinal findings. Depending on the earlier date, zero or two eyes show a clinical decline. No earlier injury grade was available. The [task graph](TASKS.md) now includes four follow-up checks. Across 18 batches in the [prespecified timing test](validation/profiles/parallel/README.md), four workers saved 81 ms against a serial median of 440 ms. Two workers took longer than one and the Amdahl forecast missed by 45.3%. The calculation remains inexpensive locally.

## 28 December 2026 · Check the response model in a second language and fix the timing test

The [offline calculation](validation/profiles/profiles.js) reproduced 960 control comparisons and 15 additional examples against Python and rejected 84 invalid inputs in [both JavaScript entry points](validation/profiles/parity.cjs). Decisions use integer arithmetic before rounding for display. [A separate shape check](validation/profiles/Slope.md) shows how the number of compatible rabbit profiles changes when light input can vary by at most 10%. Allowing steeper curves changes the answer. Neither slope nor light change was measured.

The [new timing plan](validation/profiles/parallel/Plan.md) defines the work, startup costs and four-worker prediction rule before running the comparison. This tests a calculation on five animals’ repeated records. It cannot establish how fast researchers find evidence.

## 28 December 2026 · Separate changes in individual eyes from mouse averages and test the ERG prediction

[Shayan’s plotted changes](validation/leads/shayan/README.md) require movements in both directions between adjacent visits **if** all ten eyes and their references are the same. All five mouse means can move together anyway. One missing link can remove the guarantee. [The Zhang follow-up](validation/leads/zhang/README.md) found overlapping study descriptions and [a strong cross-group contrast](validation/leads/zhang/Yang.md) that cannot substitute for an earlier measurement. For [Crabtree](validation/leads/crab/README.md), a guarantee of 3–6 positive structural averages alongside a low clinical grade becomes **0–4** if both readers must be positive under whole-grade assumptions. Three pairs of original readings would be particularly informative.

In a separate [predeclared comparison using known rabbit data](validation/profiles/Control.md), the reciprocal ERG prediction lost to a geometric-ratio baseline in all nine eligible eyes from five animals. Median error was 22.29% versus 15.63%. The [ordered response test](validation/profiles/Method.md) also shows that six of ten five-level profiles already violate the within-visit ordering at 10% tolerance. The [independent replay](validation/profiles/Checks.md) checked 1,184 gain sets. No conditional result supplies a missing eye key.

## 28 December 2026 · Reopen the four leads and specify a stronger optical test

The [live graph](TASKS.md) now covers twelve tasks, including parallel reviews of Shayan, Zhang, the Harvard deposit and Crabtree. The [analysis plan](validation/leads/PLAN.md) specifies a test of a held-out electrical response, a separate check of how far a change in light delivery can explain a profile, and simulated eye records with known underlying changes. Existing rabbit summaries were already known. These checks can challenge a measurement assumption, while the three independent validation questions still require original source records.

## 28 December 2026 · Verify the corrected release from public downloads

[The corrected release](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-validation.1) is public. [All five anonymous downloads](validation/Verification.md) matched their published SHA-256 digests. Both manifests matched the tagged source, with 14 compact and 580 full-project files. The downloaded project passed all 166 commands and 256 unit tests, plus the separate [graph, package and timing checks](parallel/review_checks.py). The compact report ran offline. [65 of 65 tasks](TASKS.md) in the current graph are complete. All three independent validation questions remain open.

## 28 December 2026 · Complete all eight release checks

The [clean preflight build](https://github.com/beta-cygnus/uveitis-research/tree/1f934c76a3a0aad16ef3786aabfc5d0e40e071a9) matched all 580 tracked files. The extracted project passed 166 commands and 256 tests. The [supplemental checks](parallel/review_checks.py) verified the graph, handoff schedules, forecasts, eye-pair bounds and the standalone kit. The [corrected kit](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-validation.1) ran offline across four widths with and without ERGs. The earlier release remains available for timing replication.

The [public register](TASKS.md) has 40 prior tasks, 57 research tasks and eight release checks complete. The [three external questions](parallel/Readiness.md) still need linked original records. Next, check one report’s complete roster and separate grades first. Coverage and ERG quality can be checked independently. Stop if the result would change no report or review decision.

## 28 December 2026 · Time the public release and check the ERG denominator

The [prespecified 166-command timing trial](parallel/release/Results.md) ran the public ZIP 17 times. All checks passed with identical output. Medians fell from 72.14 s with one worker to 20.51 s with four, a 3.52× speedup including the change in submission order. The earlier Amdahl fit overpredicted the four-worker time by 41.10%. A new fit to just one and two missed by 10.10%, slightly beyond the specified tolerance. Four was fastest in every block. [The graph](Current.svg) separates those software timings from the equal-duration scheduling proof. The [supplemental checks](parallel/review_checks.py) run separately.

[Chu’s thesis comparison](validation/reference/README.md) uses a reference from three additional mice. Assuming nearest-percent rounding, the direction of the 67% versus 17% threshold comparison survives every grouping of the observed eyes into represented animals for both the “at least one” and “all observed eyes” rules. Restricting the denominator to complete pairs or adding the unobserved fellows can reverse it. The independent enumeration covers 19,291 allocations through 24 eyes. The thesis also reports a similar decline in controls. There is no public eye key connecting the illustrated changes and recordings. The evidence register stays at 62 selected entries. [All three validation questions](parallel/Readiness.md) remain open.

## 28 December 2026 · Check the full graph and the cost of handoffs

Five of the eight release checks have passed. The [corrected compact form](Review-plan.md) passed a [standalone check](parallel/kit_check.py) with and without ERG, including a comparison with independent SQL counts. The [current graph](Current.svg) shows the timing, audit and publication steps still to finish at this checkpoint.

The [65-task schedules](parallel/Combined.md) attain 65, 34, 24 and 20 equal steps with one, two, three and four interchangeable workers. The chain of 20 rules out a faster schedule even with extra workers under these assumptions. The [handoff calculation](parallel/Cost.md) changes the operating choice. If the recipient needs one setup step, moving just one timing task saves a step. If the lead also spends a step on the handoff, neither transfer saves time. These are model results. Actual research speed was not measured.

## 28 December 2026 · Separate the review forms and check what specialists can take on

[The two-visit form](Review-plan.md) now asks for counts the compact report actually shows. Its original third-visit instruction belongs in the [longitudinal form](Longitudinal-plan.md). The [source checklist](parallel/Readiness.md) separates which archive records can advance the grading, visibility and electrical questions. All three remain open.

The [specialist schedules](parallel/owners/README.md) verify that the 57 original tasks need 18 equal steps if everyone keeps the original role. Moving two timing tasks to one qualified colleague can reach the 16-step lower bound with zero handoff cost. The [register](TASKS.md) also tracks the new release checks. [The independent timing checker](parallel/release/check.py) passed [six synthetic tests](parallel/release/test_check.py). The full trial is in progress.

## 28 December 2026 · Verify the downloads and lock a forecast for the shipped package

[All five release downloads](parallel/release/Receipt.md) matched their checksums without a login. The [updated register](TASKS.md) keeps the 57 original tasks intact and adds eight release checks, including a review of the separate two-visit and full-schedule form instructions. [Two predictions](parallel/release/Plan.md) are fixed before measuring the actual 166-command program. At four workers the earlier Amdahl fit predicts 2.49× speedup. Using the earlier measured ratios with a schedule adjustment predicts 3.29×. The difference is large enough to matter for planning.

## 28 December 2026 · Complete the validation package checks

The [preflight source export](https://github.com/beta-cygnus/uveitis-research/tree/f3628fae4c01f2126e25a6c2f36d576bf17fea32) matched all 557 tracked files. The [three verification modes](validation/Verification.md) passed 154, 162 and 166 commands respectively, including 256 unit tests each. Both ZIPs passed manifest checks. The extracted reviewer kit ran offline with and without ERG data. All 57 new tasks and 40 earlier tasks in the [public register](TASKS.md) are complete.

**The research still needs external evidence.** A complete independent same-eye roster, comparable fields with masked assessments, and repeated quality-qualified absolute ERGs are still missing for the [three direct tests](validation/README.md). Additional computation cannot replace the original observations.

## 28 December 2026 · Adopt the measured schedule and prepare the Bristol package

[The two-page discussion note](Review.pdf) contrasts two constructed assignments of identical totals, reports conditional visibility simulations and walks through an explicitly fictional cohort. [The reviewer guide](Review.md) includes a no-ERG check. Removing the ERG file preserves the four corroborated stable-total rises and leaves all three corresponding vitreous falls without a functional test.

In the [prespecified scheduling trial](parallel/kernels/Dispatch.md), staggering local browser work reduced paired wall time by 5.2304% on the 152-command workload. All four pairs favoured the change. The dispatcher uses it only for four-worker browser runs. The [expanded verification](validation/Verification.md) passed 166 commands and 256 unit tests. These timings are separate from [the one-to-four-worker trial](parallel/kernels/README.md). Final archive and release checks remain.

## 28 December 2026 · Separate visibility changes and trace quality, then check fixed-work speed

[The lab report](Review.md) now separates field changes and measured structural pairs. [The extended ERG format](Columns.md) keeps the source response label, numeric amplitude and technical quality distinct. [Cross-engine tests](window/Parity.md) agreed on 45 reports and 49 rejections including the 25,000-eye limit. All 163 current commands and 253 unit tests passed.

[The fixed 152-command workload](parallel/kernels/README.md) took 58.52, 35.16, 23.61 and 18.79 seconds with one to four workers, respectively. All 3,952 command executions passed. The four-worker speedup was 3.115× at 77.88% efficiency. The Amdahl predictions at three and four workers missed the prespecified tolerance by overestimating time by 15.94% and 24.96%. [Independent arithmetic](parallel/kernels/audit.py) shows why extrapolating constant overhead failed. A [final order comparison](parallel/kernels/Order.md) will test whether the extra browser check changes the scheduling decision. The three independent evidence questions remain open.

## 28 December 2026 · Check Bristol reporting limits and certify the four-agent plan

[Bristol’s aggregate curves](validation/ward/README.md) admit more than one eye count. [Using only 1–4 grades](validation/ward/alt/README.md), five constructed examples match the two plotted means and SEMs to 0.001, preserve every paired total and both structural histograms, yet permit zero to four rises in the four tied eyes. The [local test](validation/ward/alt/demo.py) reproduces all five and withholds corroboration. These are numerical examples. The two dates are neighbors on a plot, with no proof of consecutive scheduled visits. [Three further source records](validation/animal/README.md) bring the targeted review to 62. All direct questions remain open.

[The schedule certificate](parallel/Graph.md) gives a 16-task chain and a feasible 16-step arrangement of all 57 tasks for four interchangeable agents under equal durations. [The graph](Task-Graph.svg) shows every task. [The faster score calculation](parallel/kernels/Exact.md) and [path search](parallel/kernels/Paths.md) matched the reference histories, costs and files. In all four planned comparisons with 152 commands at four workers, the changed code won, with 13.20% median paired savings. The separate worker-count experiment is underway. The timing snapshot predates new checks in this update.

## 28 December 2026 · Test one report locally and audit the full queue

[The Bristol decision](validation/README.md) asks when a stable total warrants a qualification. [Lab report](decision/README.md) now checks the complete eye roster, full-field coverage, masked readings and comparable ERGs offline. In the invented example 9 eyes have stable totals, 6 have matching clear fields, 5 of those have higher structural grades and 4 pass both readers. [Independent SQL](window/Independent.md) and [two engines](window/Parity.md) check denominators and errors. All 152 commands including four browser checks and 234 unit tests passed. The separate large test covered 25,000 and 25,001 eyes.

[Rechecked sources](validation/Rechecks.md) leave all three validation questions open. In [two compatible rat reconstructions](validation/crab/change/audit/README.md) the same side reassignment reverses all six directions. [Retrying image alignment](validation/attempt/README.md) has no guaranteed additional yield from method totals alone.

[Four workers](parallel/schedule/Results.md) ran the fixed 137-command order B in 18.84 s versus 55.50 s with one. The prespecified four-worker forecast passed, the three-worker forecast missed and the improvement from changing order fell short of 5%. Keep order A. Set four workers by default. [Next test](parallel/kernels/PLAN.md) holds all 152 commands fixed while changing two computations.

## 28 December 2026 · Why both the side and the denominator can change the answer

[Day 12 to 14 in the rat study](validation/crab/change/README.md) requires at least one declining bilateral average among animals with positive terminal structure, yet allows **zero to all six** affected right eyes to decline. This leaves the same-eye question unresolved.

[Replaying Bristol’s 113 direct volume labels](validation/pairs/README.md) gives 84 possible distinct-day comparisons. A numerical match to 95 is possible only in this particular exercise after two unsupported changes. [Even a unanimous hypothetical result in 43 pairs](validation/yield/README.md) would need another five positives to demonstrate a majority among 95.

The [one-window local report](window/README.md) checks eligibility, component grades, masked reviews, comparable fields and repeated ERG. Its 15 unit tests use invented records and include all possible unknown-status assignments across 160 small fictional rosters. Independent replay is in progress.

## 28 December 2026 · Bristol’s selected pairs and a terminal rat comparison

The [Bristol registration study](validation/Tian.md) screened 95 longitudinal OCT pairs. The thesis identifies 43 as candidates and the related paper documents 31 successful registrations in 43. The 72% success figure applies to the selected comparisons. Field visibility and lesion grades still require separate evidence.

In [Crabtree’s terminal measurements](validation/crab/README.md), at least three of six positive tissue scores accompany a day-14 right-eye clinical grade below the first explicit haze category, **if** the histology is right-sided and the plotted errors are conventional standard errors of rat means. [A second argument](validation/crab/audit/README.md) agrees. Ignoring error bars lowers the minimum to one. The paper conflicts on the side convention. No normal eye is required, and no earlier tissue change is observed.

The [source register](validation/Evidence.md) now covers 59 entries. The [new lab comparison protocol](window/Protocol.md) fixes a single interval and report before linking any records. All three external questions are still open.

## 28 December 2026 · Freeze the full-queue scheduling test

The [protocol](parallel/schedule/PLAN.md) compares the original and staggered order on the [same public revision](https://github.com/beta-cygnus/uveitis-research/tree/204b2798c9413e837ea9f623b164f9003460fd8d). All 477 source files matched the Git objects after a public download. The 137 checks include local browser tests. A change must save at least 5% by paired median, win at least three of four pairs and have positive median savings in both order groups. We will retain all runs.

## 28 December 2026 · An offline review tool and a separate check of every conditional choice

[Validation.html](Validation.html) works as one offline file. Three score assumptions, 208 budget choices, paired-grade limits and exact ERG thresholds are available without a server. A [separate browser replay](decision/README.md) matched 5,013 decisions about a deferred visit and 8,388 single-input resets. The complete queue passed 137 commands and 214 unit tests. These verify the software.

The [cost calculation](bridge/value/README.md) tests when a second retrieval would actually save time. The [Shayan recheck](validation/Shayan.md) supports ten eyes as the intended denominator. The unresolved 3.1 versus 3.5 discrepancy cannot be explained by averaging five complete pairs. A [Zhang conference report](validation/Zhang.md) may overlap the journal study. Neither finding supplies missing eye keys.

The [task graph](TASKS.md) now distinguishes checks of costs, browser behavior, uncertain publications, full-queue timing and a one-window lab report. The three external questions remain open.

## 28 December 2026 · What can a limited archive review guarantee?

[All 264 fixed schedules](bridge/Cost.md) matched a [second calculation](bridge/proof/README.md). Fourteen visits can cover 12 candidate intervals in two mice, or eight across all six while retaining all seven bilateral examples. The worst-case missed eye counts are 38 and 42 respectively. These limits concern the original six mice only.

One hypothetical [missed category](bridge/adaptive/Stress.md) raises the fixed list from 58 to 65 of 72 visits. Two uncertain [recorded totals](bridge/quality/README.md) can raise it to 71. A full review is preferable if checking the sums would use the saving.

The [source register](validation/Evidence.md) distinguishes 58 source records from independent cohorts. [Chen’s serial mouse images](validation/Chen.md) support a same-eye comparison. Poor earlier visibility prevents dating the structural change. All three external questions remain open.

## 28 December 2026 · Calculated which original visits a lab can prioritize

The [screen](bridge/README.md) identifies 50 of 66 weekly intervals that could contain a vitreous decrease and structural rise in the same eye. Retrieving both endpoints takes 58 of 72 visits. One feasible history contains such a change in all 50 and another contains it in just one. The [two-stage alternative](bridge/adaptive/README.md) needs 39–58 visits. The [budget check](bridge/budget/README.md) shows how maximizing coverage can concentrate a small sample in two mice. The bounds require accurate sums. Current work challenges that premise.

[Independent masks on unchanged photographs](exposure/README.md) show why a change of label matters. [Repeated rabbit measurements](repeat/README.md) show how the ratio to the fellow eye can fall even as absolute amplitude rises. The workbook timing conflicts with the article. In [a potential mouse join](function-check/README.md), 24 of 61 matching local numbers disagree in sex or genotype. None of these separate checks proves a new injury in the original mice.

The [109-command timing comparison](parallel/Work.md) ran 3.28× faster with four local workers, saving 69.5% of median wall time. The original Amdahl prediction was 9.26% optimistic. Cross-checking [two offline calculators](decision/README.md) now covers every legal grade input, 6,675 amplitude cases and 114 invalid inputs. [Current assignments](TASKS.md) include the evidence register, visibility stress and an eye-event budget.

## 28 December 2026 · Set a transfer test for the larger local queue

The [new comparison](parallel/Expansion.md) freezes 109 Python commands in the preceding commit. It includes a three-worker run and tests whether the previous 3.58% effective serial fraction predicts the expanded workload. This runs alongside four research assignments. No time estimate for literature discovery is implied.

## 28 December 2026 · Located repeated same-eye recordings and checked which visits could change the score result

In [a historical birdshot series](serial/README.md), across 12 eyes in six people whose bilateral vitreous cells went from detectable to quiet, mean bright scotopic amplitude rose but five values fell. One fell at least 25%. [Independent reading](validation/Overlap.md) confirmed timing differences, cohort overlap and an ambiguous angiography label. No synchronized record of image and trace quality was recovered.

[A single missed grade](components/Visibility.md) can take the whole-score disagreement from 1/12 to 0/12 or 2/12. An [independent calculation](components/vcheck/README.md) identifies a different route to 2/13 through a formerly tied total. [Opposing movements](flip/README.md) hidden by stable sums occur in one illustrated animal series. These anterior eye grades give no retinal replication.

[Matching selection rules](outside-transfer/matched/README.md) preserves different dark–light orderings between the two mouse archives. Deleting seven extreme observations changes the ordering in Paris. [Current work](TASKS.md) includes a [planned rabbit repeatability comparison](repeat/PLAN.md), checks of cross-study keys and a repeated-reader analysis on unchanged photographs.

## 28 December 2026 · Tested all feasible eye histories under four definitions of a decline

In these [six published mice](components/README.md), the vitreous score fell 23 times across 66 weekly intervals. S, a structural grade, rose in seven of the 23. The complete score fell 12 times with one S rise. That one disappears if we omit visits where the plot and caption conflict. The M4 interval forcing a same-eye event has a **rising** complete score. This is a comparison of ordinal grades. The data cannot date tissue damage.

Two [independent algorithms](components/independent/README.md) agree on 24 sets of eye-level bounds. Each of 96 [hypothetical witness histories](components/witnesses.csv) reproduces its target. The [next sensitivity check](components/Visibility-plan.md) asks what a missed structural grade can do to both the event and its denominator.

In [60 different control mice](outside-transfer/README.md), the 20% shortfall rule for three of six measurements occurred in 2.66% of all-right dark assignments and 0.06% of all-left dark assignments. The difference was larger under light adaptation. The Paris sample has no recording dates and deserves a separate analysis. The [register](TASKS.md) now tracks matched selection rules and a newly located human table.

## 28 December 2026 · Resolved the mouse plot ambiguities and challenged the side pattern elsewhere

[Separate drawing objects](theses/README.md) in the Auckland thesis confirm 234 plotted values. [Ignoring the three target panels](validation/Vector.md), a second computation identifies the same one of 128 sets. Our earlier description of A3c was incorrect. It totals all six components. The plot matches 78 of 78 sums. These are the original mice, without eye keys. The [planned score comparison](components/PLAN.md) will separate a change in vitreous from a change in total score.

In [60 other control mice](outside/README.md), the right b-wave was smaller in 33 in the dark and 37 in the light. The relative direction from JAX failed to reproduce at that facility. Applying a fixed side correction across studies is unsupported. A [veterinary coding check](partial-link/README.md) also shows why an absent flare cannot fill in missing cell grades. The [current work](TASKS.md) includes a second algorithm for the eye bounds, a side-assignment test and a search for repeated recordings.

## 28 December 2026 · Tested image visibility, opacity flags and fixed-side comparisons

Of 74 [uveitis photographs](fields-link/README.md) independently passed overall by three readers, eight had low contrast according to all three. A relevant [rat series](rat-link/README.md) illustrates the effect of excluding poor views, conditional on an uncertain denominator. The [Bristol workbook](validation/Bristol.md) contains molecular tables and no extracted eye-grade crosswalk.

In the [mouse measurement control](control/README.md), the lens flag identified the lower dark response in 66/127 cases. Side differences persisted in [4,048 reserved pairs](control/Holdout.md), with important date and missingness limits. A [six-mouse scenario](control/Design.md) crossed the illustrative shortfall rule in 26.15% of all-right assignments versus 6.08% of all-left assignments. The result is specific to this archive and earlier dates dominate. A [duplicate-source audit](order-check/README.md) confirmed thousands of overlapping records. No correction factor or evidence of disease progression follows.

[Independent checks](validation/Checks.md) cover identity, alternative denominators and the allocation calculation. [Current tasks](TASKS.md) include a different recording facility and new source plots for the earlier six-mouse study. None of the three external preclinical questions has yet been settled.

## 28 December 2026 · Linked individual observations and measured four-worker speed

In [one primate eye](animal/README.md), clear vitreous from day 14 coexisted with day-28 foveal atrophy and smaller responses than the fellow eye in all four printed conditions. The missing baseline and the earlier lens problem matter. In [a human series](human-link/README.md), 9 of 40 eyes without recorded anterior reactivation had both fibrosis and subnormal ERG. A [separate serial check](human-link/Serial.md) found 5 of 12 eyes below an illustrative amplitude threshold despite stable broad fundus grades. Human cohorts may overlap. [Rodent group summaries](rodent/README.md) still lack individual joins. No source passes all three preclinical tests.

The [frozen release queue](parallel/README.md) ran 3.596× faster at four workers. The median Amdahl forecast missed by 0.46%, although three blocks exceeded 10% error. An independent recount of the first mouse opacity sample prompted a [held-out side comparison](control/Holdout-plan.md) before retrieving the remaining amplitudes. The [register](TASKS.md) adds checks of masked reading, side bias and recurrent rat outcomes.

## 28 December 2026 · Identified a same-eye optical control before examining ERG values

The [measurement plan](control/PLAN.md) fixes a side-specific test using IMPC mouse records. The 269 mice with matching identifiers include 281 unilateral opacity flags. None of the 20 abnormal vitreous records matched the selected ERG series. This can test a measurement assumption. The search for direct uveitis replication continues.

## 28 December 2026 · Started the independent validation round

The [current task graph](TASKS.md) separates four concurrent searches from the three unresolved evidence questions. The [plan](validation/PLAN.md) defines what would support an independent test, how to handle partial matches and how to time the fixed 69-command release queue. No new replication is claimed. The previous 40 completed tasks and their evidence remain in the register.

## 28 December 2026 · Published the verified kits and rechecked the earlier software

The [versioned release](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28) contains the small lab kit, the full research archive, the standalone tool and the brief. All four downloads matched the reviewed files without signing in. The tag fixes the version used for the [verification record](VERIFICATION.md).

Separately, a follow-up review of the earlier classification project found its rule-loading failure resolved. The updated suite passed 568 tests with an optional solver. Identical results on generated cases still leave the coverage of [published criteria](https://discovery.ucl.ac.uk/id/eprint/10126644/1/Dick_SUN_VKH_classification_criteria_2020.pdf#page=17) and agreement on alert inputs as separate questions. No classification logic or private project files are included in the Bristol materials. The preclinical findings are unchanged.

## 28 December 2026 · Release checks and next decisions

All 40 current project tasks are complete. Three [external evidence requirements](TASKS.md) remain open. The [reproduction record](VERIFICATION.md) covers clean extraction, 74 commands, 148 unit tests and the separate compact-kit browser check. The [next study priorities](NEXT.md) specify when a linked comparison is worth pursuing and when to stop.

The [release downloads](https://github.com/beta-cygnus/uveitis-research/releases) separate a small lab introduction from the full research snapshot. Verifying individual sides, matched retinal fields and recording quality requires the original records. No private records or original study media are included.

## 28 December 2026 · Lower the priority of one archive for the three-outcome test

All 12 [registered components](ledger/Harvard.md) of the Harvard candidate were identifiable through public file metadata during the outage. Seven point to Figure 7 ERG data. None specifically names the Figure 6 ocular measurements. The paper describes grade averaging by mouse and gives two different follow-up dates for ERG. The files may still support an electrical response check. Matching individual eyes, independent grade components and recording conditions are unverified.

## 28 December 2026 · Try the matching example offline

[Explore.html](Explore.html) now includes **Eye match**. Change the week or the mouse whose complete structural histories are exchanged. Expand the constructed grades to see which rise changed groups. This exercise never guesses the correspondence in an actual archive. The [brief](Brief.pdf) and [tour](Start.md) show how it affects the proposed review.

The calculator matched all 84 Python reference settings. The browser test exercised seven views at five widths, including an empty comparison, a reversal and a week where the match leaves the comparison unchanged.

## 28 December 2026 · One eye match can reverse a weekly comparison

In a [constructed example](pairing/README.md) for weeks 11–12, exchanging one mouse’s two structural histories changes the structural rise fractions from 2/5 versus 1/7 to 1/5 versus 2/7. The first group has a vitreous decline. Every reported total remains fixed. This illustrates a linkage requirement and gives no evidence of error in the source.

The [fellow-eye analysis](pairing/Fellow.md) finds two mouse-weeks guaranteed to carry information about side. Neither direction is determined. Different calculations agreed on 712 attainable pooled count tables with opposing movements excluded and 48,890 when allowed. The expanded check passed 74 commands and 148 unit tests.

## 28 December 2026 · Check what an uncertain eye match can change

The [comparison plan](pairing/PLAN.md) asks if one unknown left-right correspondence can reverse the comparison even when all unilateral histories are held fixed. It also separates each week's comparison from the pooled and fellow-eye analyses. The first public package at [0a93cd0](https://github.com/beta-cygnus/uveitis-research/commit/0a93cd0e3000a73f335bef32b476355f4f5f3506) matched all 236 tracked files on download. Its clean extraction passed 67 commands, 134 unit tests and a separate compact-kit browser check.

## 28 December 2026 · A brief and a comparison that can run at the lab

The [four-page brief](Brief.pdf), [local review form](Review-plan.md), [empty CSV header](Columns.csv) and [short walkthrough](Start.md) are ready. In Check records, select one scheduled interval and visibility group. Compare structural rises among eyes meeting the vitreous fall criterion and those below it. Both groups get their own distinct-animal counts. Enter the original study schedule when selecting local data.

A 50,000-row fictional test checked both thresholds, including a mouse contributing to both comparison groups. The expanded verification run passed 67 commands and 134 unit tests. We have not run an independent Bristol archive or established laboratory demand.

## 28 December 2026 · Simulate when optical gain could hide a local response loss

The [new local function view](app/README.md) asks how large a loss could leave the measured whole-eye amplitude unchanged. In one invented [scenario](spatial/README.md), complete loss of a region supplying 10% of the response is offset exactly by 25% more effective light at half saturation and unit exponent. Different gains, timing or changes elsewhere can break that calculation. [An exact ambiguity](evidence/Identification.md) also explains why additional uncalibrated strengths may not separate attenuation from response loss.

We verified 1,665 common-gain cases, 324 unequal-gain scenarios and 1,260 finite reverse-direction checks. The [offline verification driver](verify.py) passed all 66 commands with the optional browser check. These tests establish computational consistency. None supplies empirical regional weights.

## 28 December 2026 · Replay the source choices

The [source reconstruction](source/PROVENANCE.md) records the nine ambiguous readings and reproduces 27 candidate paths and 25 reading rows. Group summaries alone retain two OCT layer readings. Marker fragments and drawing order favor one under explicit assumptions. The wider 96 combinations meeting the structural limits remain in the sensitivity analysis. These are readings of the same published plots.

## 28 December 2026 · Keep measured vitreous declines when structural views are lost

The [fourth browser example](app/README.md) starts with zero rises in one completely graded window. Retaining [all five measured vitreous declines](missing/README.md) permits one or two structural rises. Allowing vitreous grades to be missing too changes the denominator. The [full-schedule sensitivity](denominator/README.md) optimizes numerator and denominator together. This example is fictional. If a lost view has no meaningful 0–4 structural grade, report only measured counts and exclusions.

The updated [browser checks](webcheck/README.md) compared 576 complete reports and 628 rejection decisions with the offline Python calculations.

## 28 December 2026 · Test what a global response or combined score can hide

In [one Bristol scoring example](anchors/README.md), ten of 40 abnormal structural sectors also contain the ten marked abnormal vessels. Overlap does not prove which finding caused a sector to be counted. Do not subtract it or call the structural and vascular terms independent.

[Individually followed human eyes](linked/README.md) demonstrate residual field defects despite recovery of the full-field electrical response. The repeat inflammatory grade needed to test the whole sequence was unavailable. This motivates an explicit local-versus-global sensitivity calculation.

We also [compared two ways of selecting mouse images](reread/README.md). Within each comparison the earlier-grade rule determined the number of available slots. The study did not measure the results of rereading. Where earlier grades appeared informative, resolving ties differently or removing a single mouse could remove the advantage. We stopped before fitting a predictor.

## 28 December 2026 · An offline tool for the first lab discussion

[Save the workbench](https://raw.githubusercontent.com/beta-cygnus/uveitis-research/main/Explore.html) and open the file in a browser. Vary the placement of missed grades, challenge the thickness result and explore the optical assumptions. The archive panel runs scheduled same-eye counts, a three-visit persistence check and consistent grade changes across consecutive windows. Start with the fictional inputs. The [display and browser checks](app/README.md) cover computed results, local input, error handling and five screen widths.

## 28 December 2026 · Check the grade boundary and the value of retaining side labels

A one-category change to a single eye’s vitreous grade at one visit, with both anatomical readings fixed, can remove either illustrative guarantee in the Auckland figures only across [the grade 1 to 2 boundary](read/README.md). An artificial swap of two mouse totals can remove both despite preserving group summaries. No evidence suggests that this swap occurred.

In [Dušek and colleagues’ supplementary grades](https://doi.org/10.3390/cells10010023), 6 of 50 complete mouse rows in panel 2A had inter-eye differences in both day-27 fundus and day-28 histology grades. All six higher sides agreed. Holding group-specific side counts fixed already forces more agreements than disagreements among those six. The [side analysis](side/README.md) and [Bristol decision review](value/README.md) support checking endpoint reporting before training a predictor. We added checks of a fixed rereading budget, lost views and overlapping score components.

## 28 December 2026 · Measure parallel execution against a held-out prediction

Four workers took a median 1.672 s for eight fixed cases, compared with 4.407 s at one worker. The [measured speedup was 2.636×](replay/README.md). Fitting Amdahl’s law on one and two workers predicted 2.478 s for four, an overestimate of 48.22%. It failed the planned 10% tolerance. The benchmark supports using four workers for this batch on this desktop. It does not measure the speed of research or forecast other machines.

## 28 December 2026 · Compare each eye through the next scheduled visit

[A Bristol thesis, Fig. 4.3](https://research-information.bris.ac.uk/ws/portalfiles/portal/297442143/Amy_Ward_Thesis_Final_Edits_.pdf#page=149) illustrates late scarring and improved visibility using different eyes. The [new archive analysis](persistence/README.md) keeps the eye and schedule fixed, tracks losses of view and asks whether the grade is still elevated. Verify comparable retinal fields in the original images before interpreting this output.

The [uncertainty calculation](intervals/README.md) avoids correcting the same visit two different ways. In a fictional six-window example, only one original rise must survive, yet at least two rises remain when every window is checked. [Python and browser tests](webcheck/README.md) now compare all three analyses. The [task graph](TASKS.md) adds vitreous-grade error, laterality and a review of prior work to the remaining checks.

## 28 December 2026 · A second structural measure limits the visibility explanation

Of 23 bilateral vitreous declines, ten coincide with a higher fundus structural score or OCT retinal-layer score in the nominated reading. Allow a single missed category per measurement in eyes starting at vitreous grade 2 or higher. [At most nine of ten can avoid worsening in both measures across both eyes](joint/README.md). Requiring both corrected measures to stay flat leaves eight.

At M6 weeks 7–8, at most one eligible eye could have a hidden grade. The layer total rose by two. The same limit holds across 96 compatible readings, but allowing a two-category miss removes it. The eye with the rising layer score may differ from the one with the falling vitreous score. The layer grade can later decline and cannot establish permanent injury.

## 28 December 2026 · Optical sensitivity of the electrical endpoint

An eye in a [published equine series](https://edoc.ub.uni-muenchen.de/8806/1/Eckenweiler_Judith.pdf#page=120) had a b-wave of 23.8 followed by 30.7 µV. With the later response as reference, the first was 22.5% lower. Depending on how close the reference response was to saturation, an unchanged rising response curve would require about 22.5%, 36.7% or 74.4% less effective light to account for the difference. These are [conditional scenarios](optics/README.md). The study did not measure transmission and a light-adapted response can turn downward. A grade change cannot calibrate this effect.

## 28 December 2026 · Four parallel workstreams

The [task graph](Task-Graph.svg) and [register](TASKS.md) track visibility, function, anatomy and archived visits. At this checkpoint 18 of 27 work items are complete. The next tests address shared error across structural measures, possible optical effects on ERG, and whether a structural rise survives the next scheduled visit. Three external evidence needs remain independent of software completion.

## 28 December 2026 · Anatomy and later function in human reports

In a [published VKH table](https://link.springer.com/content/pdf/10.1007/s10633-025-10080-9.pdf#page=5), 12 of 28 eyes with subnormal full-field ERG at month 48 had fibrosis at month 12. If all 28 contributed integer anterior relapse counts, [at least four of those twelve had no recorded anterior relapse](human/README.md). One missing record reduces that minimum to three. Dropping the SD assumption removes the positive guarantee. This distinguishes a compartment-specific history from posterior activity and an abnormal test from a declining amplitude.

A [related masked mouse study](zhu/README.md) has compatible grade and ERG changes, but the unit is unresolved and a three-pixel allowance removes a positive overlap guarantee. Neither report supplies the requested independent linked animal dataset.

## 28 December 2026 · A mouse comparison without guessing which dots match

In [one published mouse series](https://doi.org/10.1016/j.exer.2026.111312), five distinct week-12 marks fall within 5 µm of baseline total thickness and eight electrical responses are below the same eye's baseline. If the two plots come from a common set of ten eyes, [at least three eyes must meet both conditions](thickness/README.md). This uses a two-pixel chart-reading allowance. Three pixels still leaves at least two eyes but [removes the guarantee of a deficit above 50 µV](critique/README.md). A narrower ±2 µm band forces no overlap. Neither band defines recovery.

The [activity plot and printed mean disagree](mouse/README.md). We retained both readings and checked the [source record](mouse/Follow-up.md). Positive plotted fundus scores in all ten eyes add no discrimination. No eye-specific links, change in scar burden or treatment effects are inferred. The [independent thickness read](thickqa/README.md) and [fellow-eye analysis](errors/README.md) test distinct sources of uncertainty.

## 28 December 2026 · Placement changes the visibility result

Holding the number of hypothetical one-grade misses at nine, the expected number of strictly explained intervals out of seven is 0.19 with unrestricted placement, 0.27 among elevated grades and 0.91 just before a same-eye vitreous fall under one reference eye distribution. The previously reported maximum of seven requires very particular placement. [Full simulations](model/Simulation.md) include four eye distributions and an [independent check of persistence](sensitivity/README.md). A [seven-horse series](vet/README.md) adds real eye-level comparisons but only two explicit anatomical findings and no verified structural negatives. The [browser and Python calculations](webcheck/README.md) were cross-checked on synthetic inputs.

## 28 December 2026 · Independent animal evidence and an archive tool

[Five historical rats](ledger/README.md) had no continuing inflammatory cells at the endpoint, yet had photoreceptor loss and abnormal ERG. No numerical rodent uveitis series with all three outcomes keyed to the same eyes was verified in the [targeted search](ledger/SEARCH.md). In two [adjacent primate studies](adjacent/README.md), direct eye labels and a separate six-eye bound show why a macular measurement, a local lesion and a right-to-fellow ERG ratio cannot stand in for one another. The [offline auditor](archive/README.md) now counts all three endpoints in comparable existing eye records and keeps ungradable observations separate. The [field model](fields/README.md) tests how a 25% area threshold can be crossed with unchanged anatomy.

## 28 December 2026 · What a visibility-only explanation would cost

One hypothetical missed category can erase the only forced same-eye example. In the selected reading, nine one-grade under-readings placed across seven specific mouse-weeks can make all seven marked rises consistent with stable structure in both eyes. At a minimum starting vitreous grade of three, at most five remain explainable. Nothing establishes that even one miss occurred. [Exact counts and histories](model/README.md) and the [independent proof](proof/README.md) agree across 384 settings. [Visibility evidence](clarity/README.md) includes Bristol’s special lost-view code and explains why no calibrated correction is applied.

## 28 December 2026 · Same-eye visibility study opened

We preserved the [source trajectories](source/README.md) and [analysis plan](model/PLAN.md) before calculating eye-specific visibility scenarios. The priorities are complete eye histories, an independent computational check, and a search for separately measured inflammation, structural damage and retinal function linked to the same eye. The plotted vitreous score measures visible findings. It is not a calibrated opacity meter.

## 27 December 2026 · Bilateral to same-eye analysis

In the [Auckland study](https://doi.org/10.3390/biomedicines11072022) one mouse-week forces opposing eye-level grade changes. Requiring changes of at least two categories removes that guarantee. Different eye assignments are compatible with the same totals. An analysis of the [Dušek study](https://doi.org/10.3390/cells10010023) also found a clinical sum that concealed opposite changes between eyes. That separate record lacks an electrical endpoint.

## 27 December 2026 · Which alternatives earned more work?

An earlier exploratory comparison on the [Auckland series](https://doi.org/10.3390/biomedicines11072022) found that simply carrying a recorded structural grade forward was hard to beat by adding vitreous grade. Removing one mouse changed the ranking of two fitted models. A separate tissue analysis changed interpretation when moving from a mixed retinal sample to a cell-specific signal. We put both predictors and pathway claims on hold pending independent, linked outcomes. These are historical decisions. The current release focuses on the same-eye problem.

## 26–27 December 2026 · Endpoint selection

An earlier pilot tested OCT bright-focus measurement, region placement and scale conversion. The available labels did not establish independent cell-level accuracy. We shifted priority to a question that can be checked in an existing archive with individual eye grades. [Bristol’s ocular inflammation work](https://research-information.bris.ac.uk/en/persons/david-a-copland/) and [prior same-eye observations](https://doi.org/10.1371/journal.pone.0063002) inform the choice. The proposed contribution is an independent test of endpoint interpretation.

## 26 December 2026 · Endpoint rules before calibration

An earlier software review reproduced four fixed-seed scenarios. A separate simulation allowed failures before the [VISUAL I endpoint window](https://www.nejm.org/doi/full/10.1056/nejmoa1509852), even while matching published summaries. Registry inclusion also depended on how free-text eligibility was interpreted. We retained paired-eye checks and explicit endpoint rules. The clinical simulations are outside this repository and no clinical claims are based on them.
