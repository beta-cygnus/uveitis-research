# Would a change in ERG recording alter a Bristol report?

**Worth one retrospective comparison if an existing statement could change.** Choose a result for which the lab already has the original, accepted electroretinograms (ERGs). Compare the published group interpretation with what survives at the individual-eye level. If no such record exists or a technical review has already resolved the issue, stop.

[One-page lab note](../../../Waves.pdf) · [Try the offline examples](../../../START-WAVES.md) · [Worksheet source](../../../Waves.html) · [Test peak error](threshold/README.md) · [Bristol rationale](bristol/Decision.md) · [Reproduce the checks](Checks.md)

## What a lab could decide

| Existing records | Question to test | Action if the answer changes |
|---|---|---|
| Same eyes and weights in a and b, same accepted flash and reference | Does the dark-adapted group difference survive removal of a shared trough? Use [group means](Use.md). | Check the baseline, positive peak and accepted sweeps before attributing a discrepancy to the trough. |
| Original animal, side, date and channel keys with absolute amplitudes | Is agreement possible only if gains vary by animal or eye? Use [individual eyes](Eyes.md). | Check which records shared hardware or a session and whether independent technical evidence supports the required changes. |
| Two cohorts present in each of two backgrounds at both dates | Does a background comparison survive both cohort trajectories? Use [two backgrounds](Background.md). | Review all four groups together. A comparison confined to one cohort cannot identify the interaction. |

For a pilot, write down the original report sentence and expected decision before opening the examples. Retain the complete eligibility list, including exclusions, and record whether the original decision changed. If limits on recording variation are unavailable, label the result a sensitivity analysis. All calculations are local. Do not share identifiable records or small subgroups.

## What we found

**The shared trough alone cannot explain one published contrast under matched weighting.** In [Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312) subtract the positive a depth from b measured from that same trough. This produces a signed peak relative to the pre-flash reference. With identical accepted signals and weights, the [Vit minus Reg difference in mean peak changes](Contrast.md) remains positive at week 8 (+81.6 to +96.3 µV) and week 12 (+68.3 to +82.2 µV). These ranges propagate chart-reading allowances and printed rounding. They are not confidence intervals. [One missing eye per group](verify/README.md) could change that conclusion under a different weighting scheme.

**A restriction on who shares a recording gain can determine the answer.** We used [60 controls from a separate study](scales/README.md) to supply hypothetical baselines. For the brighter control level at G = 1.15 and a net shift limit of 20 µV, [none of 6,070,680 group assignments](Population.md) could absorb both waves' contrast with one gain per group. With one gain per mouse, [a constructed Mdx example](mixedwitness/README.md) matches the means with shifts of 16.307 and 18.591 µV at weeks 8 and 12 even with gains held fixed over time. This example matches means only. [Why averages matter](mixing/README.md).

**Plotted points constrain the history further.** Keeping the chart dots within three pixels rules out a fixed gain per mouse across both weeks in this brighter family at the stated limits. At least one reciprocal gain would have to move by [0.00104 or more](third/Movement.md). That necessary lower bound is small and hypothetical. At four pixels, [selected assignments](mixedwitness/Dots.md) fit both weeks if gains can change, and [week 10](third/README.md) does not eliminate those examples. The later [four-pixel test with fixed gains](third/Edge.md) has one positive-peak allocation under the first reading and none under the second. The result is sensitive to rounding. No chart pairing identifies an animal.

**Independent measurements constrain interpretation.** In [nine right-eye rat pairs matched by report code](intraday/README.md), the mean signed peak change was −0.06 µV while the mean absolute change was 22.33 µV. [Matching rules](intraday/Matching.md) matter. In another archive, 13 control eyes had repeat ERGs and OCT summaries. A [stored waveform check](markers/README.md) shows that moving the positive peak can look like a trough shift. None provides a transferable bound on gain, optical transmission or reader disagreement for Shayan.

**The baseline and positive peak deserve separate checks.** In the [brighter control simulation](third/Peak.md), G = 1.10 and four-pixel chart tolerance, allowing 3 µV of independent peak error per recording leaves at least 0.60 µV of separation at week 8 even with separate eye gains. Around 3.15 µV a deliberately coordinated example fits both waves at weeks 8 and 12. This assumes separate trough errors on each date, including baseline. The [earlier limit](third/README.md) applies to the net shift. [Both archived control sides](third/Paired.md) were checked. These values do not estimate an error tolerance for Shayan. The [Peak worksheet](../../../Peak.html) recomputes the single-follow-up threshold from the lab’s own table.

## What remains external

[Shayan remains first](recheck/README.md). The original roster and calibration are unverified. [An expert-graded series](recheck/Near.md) illustrates why the direction of structural injury cannot be inferred from combined scores. The other three leads remain conditional on accessible original records. Do not join by row order or pair those studies to one another.

1. **Inflammation and injury** need separate expert assessments on the same eyes at two comparable visits.
2. **Visibility** needs independent masked assessment of readability and coverage in matched fields at both visits.
3. **Function** needs accepted absolute repeat ERGs linked to those eyes, with reference, strength, timing and trace quality.

The [Bristol-linked electrical precedent](clinic/README.md) and [public Bristol OCT comparison](fit/README.md) support a targeted archive review. They do not demonstrate a demand for this tool, a change in disease or a clinical benefit. Use only the original study's comparators. No new animal work, transfer of individual records or hosted service is needed.

[Analysis plan](PLAN.md) · [External criteria](../../PLAN.md) · [Current tasks](../../../TASKS.md) · [Task graph](../../../Limits.svg) · [Parallel schedule](Schedule.md) · [Measured timing](ReleaseTiming.md) · [Funding context and stopping rules](bristol/Decision.md)
