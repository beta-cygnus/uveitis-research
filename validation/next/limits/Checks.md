# Recheck the analysis from a clean copy

Use a full checkout or research archive. The small lab kit runs without Python or Node. It intentionally omits the research tests.

## Run the complete release check

Use `python -B -S additional.py --all --browser` here to run all 81 checks through one four-slot queue. Without `--browser` this runs 79. This includes both worksheets and both separate proofs of the four-pixel result. The chart analysis, two population searches and the early peak comparison start first. The last six commands were developed after the timing plan. The [measured speedup](ReleaseTiming.md) covers the frozen 75 commands only.

## Reproduce the original 75 checks

From this folder, use Python 3.12 and Node.js 24 on PATH. The first command runs 74 checks, including both full population searches. The second adds the browser check for a total of 75. For that check install Playwright for Node with Chromium accessible to it or set OCT_CHROME to a local compatible Chromium executable.

```
python -B -S check_all.py
python -B -S check_all.py --browser
```

Four worker slots are used by default. Add `--workers 1` for a serial replay or `--json` for the complete command list and durations. The [driver](check_all.py) launches commands from their own directories and stops on failure. It reads the included numerical extracts and saved timings. It neither downloads original studies nor refreshes the access checks. Some studies permit additional [source workbook checks](recheck/README.md) or [report checks](intraday/Methods.md) where the original files are available.

## Additional release checks

Run `python -B -S additional.py --browser` here for six more commands. They include an [independent split of the gain ranges](third/fouraudit/README.md), the [Peak worksheet](threshold/README.md), 136 exact minima and 272 checks of row order and group labels, plus [60 layout cases](threshold/browser.cjs). The combined queue above adds these six to the timed 75. For an offline calculation without a browser omit `--browser` from each command.

## What the checks establish

| Question | Check | Limitation |
|---|---|---|
| Did subtracting the trough use the right signs and weights? | [Independent bounds and missing-eye challenges](verify/README.md), [signed examples](sign/README.md) and [chart readings](Contrast.md) | Published dots carry no eye identifiers. Both readings use one image. |
| Is the two-group minimum correct? | [3,210 synthetic cases and 283 rejected inputs](differential/README.md) against independent rational arithmetic | A mathematical optimum does not calibrate a device. |
| Do grouping and animal weights matter? | [214 small rosters and 856 decisions](profilecheck/README.md) by an independent geometric method | This checks the defined equal-animal convention. Other study weights require a separate analysis. |
| Does the four-group comparison cancel simultaneously in both waves? | [24 synthetic tables and 144 decisions](crosscheck/README.md) plus label swaps, omitted-cell rejection and [direct arithmetic](bristol/Interaction.md) | No observed four-group archive was supplied. |
| Does the simulation cover its stated family? | [All disjoint control splits](Population.md), [constructed examples](mixedwitness/Dots.md), [week 10](third/README.md) and [necessary gain changes](third/Movement.md), [both recorded sides](third/Paired.md) and [an extra peak-error example](third/Peak.md), [the four-pixel boundary](third/Edge.md) and [trial selection](third/peakmarks/README.md) | The baseline panels come from a separate study. These are sensitivity tests. |
| Does the lab worksheet work offline? | [Browser checks](browser.cjs) across 144 example and width combinations, including 320 px, error handling, reset, print mode and network monitoring | Local Chromium only. This does not test all browsers or authorize sensitive data entry. |
| Could another agent shorten the schedule? | [Independent enumeration](speedreview/README.md), [task dependencies](Schedule.md) and [15 timed queue runs](ReleaseTiming.md) | Equal-duration tasks and measured computer work are separate comparisons. |

The reported [56-command speed experiment](Queue.md) stays tied to its frozen commit. The [additional checks](check_all.py) and current browser suite belong to the new release. Their total runtime is not the speedup sample. Older archive suites run separately.

**Interpretation.** Passing software tests supports the stated arithmetic and interface behavior. The [external requirements](../../PLAN.md) still require evidence collected independently in the same eyes. A coincidence between measurements from different studies cannot satisfy one of those requirements.
