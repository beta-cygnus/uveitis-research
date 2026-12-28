# When could a recording change explain an apparent ERG change?

**Ask for one original eye record before fitting another curve.** The [Shayan comparison](Linked.md) is most sensitive to the largest week-10 a-wave change in the first display. Confirm its side, its own week-0 reference and the same eye at week 8. At Bristol, first establish whether comparable absolute ERG records exist for the same archived eyes. If they do not, retain the independent [two-view OCT review](../Impact.md). No new collection is needed.

[Download kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-recording/Bristol-Recording-Kit.zip) · [One-page note](../../../Calibration.pdf) · [Offline tool](../../../Calibration.html) · [Five-minute guide](../../../RECORDINGS.md) · [Current graph](../../../Calibration.svg) · [Timing and proof](Schedule.md) · [Verification](Checks.md) · [Public receipts](Release.md)

## Three decisions for a lab

| Decision | What changed | What to check |
|---|---|---|
| Keep an eye when thickness appears stable? | In the [first Shayan series](../selection/README.md), a ±5 µm screen can set aside at least two eyes with negative dark b changes at both visits under the ten-eye, two-pixel assumptions. | Keep function records in the review even if thickness is near baseline. Confirm the reference before interpreting signs. |
| Do separate visits tell a consistent story? | In the [three-visit recording model](Linked.md) each date can fit while no one set of ten starting ratios works. [One changed link or reference](Loss.md) or a small error increase can remove the conflict. | Check the maximum a point first. For real linked records, [fit one baseline across all dates](records/Joint.md). |
| Would a brighter or dimmer input explain the result? | In [one right eye with terminal tissue scores](bridge/Inputs.md) a zero-offset model required lower effective input. A common shift of both wave amplitudes that varies by strength allows changes in either direction. | Check independent gain and marking limits. Keep optical visibility separate from effective input. |

## What became possible with the same data?

In B416 OD, use a log-slope limit of 1, a gain between 1/1.10 and 1.10, and a 10% allowance per printed magnitude. The [original fit](../pig/smooth/Exact.md) only admitted input ratios of 0.459–0.957. With shared shifts bounded by 84151/9900 µV, just over 8.50, the [full interval](bridge/Inputs.md) is **0.388–2.614**. Each ratio may use different fitted curves. Unchanged or brighter input requires at least 5.06 µV of variation in the offsets across strengths. A uniform movement of the whole trace cancels.

The [eleven-eye analysis](bridge/Unchanged.md) changes from two unchanged-input fits to five when the limit goes from zero to 10 µV. Removing the shape restrictions left all [176 minimum-offset results](bridge/Optional.md) unchanged for those gain and error choices at fixed input. Independent error estimates therefore matter more for this question than another choice of smoothness.

The same data can also fit a model without any gain cap. At 10% with a 20 µV shift limit, [six right eyes fit with gain alone](observed/README.md), three need a shift within the limit, one exceeds it and one has no common gain. With exact readings, a common trough shift alone cannot reconcile a single gain across strengths in [any of the eleven eyes](observed/Interpretation.md). [Leaving out strengths](observed/Steps.md) shows when that conclusion depends on the original step set.

These are measurements in a porcine safety study outside uveitis. They test the method. They do not provide instrument calibration, masked field grades or evidence of longitudinal tissue loss. The underlying [measurements and credits](../pig/Source.md) are available. The tissue data are terminal.

## Where to stop

* [Shayan](../shayan/Methods.md) remains first among the [four external leads](../README.md). Its two readings describe the same published chart. Original keyed absolute waves, trace quality and the exact reference are unverified. Unknown names are already covered by permutations. A changed roster is a different assumption.
* A [further check of original workbooks](Screen.md) found repeated mouse-level measurements with eyes pooled, without a valid join to structural measurements. No newly verified multi-strength, three-visit eye series was found. Real paired profiles test two dates. The additional shared-baseline tests use [explicitly fictional examples](records/Free.md) and [software checks](records/LP.md).
* Without independently justified limits, treat every fit as a scenario. Do not use the same error source twice. Without comparable strengths, absolute amplitudes, marked references and an accepted eye key, stop before interpreting longitudinal ERG. A fit cannot identify an artifact and a failed fit cannot establish damage.

**All three external evidence questions remain open.** These require an independent preclinical archive with separate inflammation and injury assessments linked by eye and visit, independently masked visibility at comparable fields and quality-accepted repeated absolute ERG. No data were combined across studies to fill missing fields.

## Reproducibility

Run `python -B -S validation/next/calibration/replay.py --node` from the full project with Python 3.12 and Node.js. Omit `--node` for the standard-library checks. [Browser checks](browser.cjs) use Playwright. Independent optional optimizers are described [here](records/LP.md) and [here](bridge/Optional.md). [The recording plan](PLAN.md) predates the main grid replay. [The input extension](bridge/Scope.md), thresholds and examples are exploratory follow-ups. Research only.
