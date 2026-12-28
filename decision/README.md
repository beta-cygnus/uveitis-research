# How to use the same-eye review tool

Save [Validation.html](../Validation.html) and open it in a browser. The self-contained file needs no server or external code. It uses no storage or uploads. The source links require an internet connection. Use approved local animal data with unrelated study codes only. Clear loaded files and close the tab after the review. All examples illustrate research decisions. No institution or diagnostic use is implied.

## Review plan and fixed budget

The first two views are locked to the [Auckland six-mouse example](../bridge/README.md). They assume two eyes are scored at every visit and the [projected sums](../components/projection.csv) are exact. Do not use these schedules for other cohorts. The assumptions are independent of any changes in the other three views.

* **Review plan.** Choose the recorded grade cap, a possible [under-read](../bridge/adaptive/Stress.md), or the alternative cap of 4. Read both sides of a mouse-week once per check mark. Question marks indicate [visits that may still be needed](../bridge/adaptive/README.md). Expand the example under the map to see which preceding and following eye scores would rule out a particular visit. Unknown neighboring allocations keep the visit. Permitting one under-read anywhere tests an underlying change, distinct from the earlier-only illustration in Paired grades.
* **Fixed budget.** For exact grades, choose a [selection requirement and a budget](../bridge/Cost.md). The slider starts at the minimum feasible number of visits for that policy. After 58 the covered candidates cannot increase. The largest possible missed count refers to eye events. A pair can have two. The display covers 208 policy and budget combinations. The full 264-row CSV includes budgets 59–72, which add no coverage. Use the [cost calculator](../bridge/value/README.md) to account for overhead.

## Paired grades and ERG comparison

The first calculation addresses a pair of visits when only the sums of the two eyes are known. The second compares recorded amplitudes with the fellow eye and with baseline. The functions in [math.js](math.js) neither collect data nor contact a server.

## Grade changes

Supply bilateral vitreous and structural totals before and after, structural cap 3 or 4 and a change threshold of one or two. The vitreous cap is 4. Each eye is assigned an integer grade with the fellow fixed by the sum. Across all assignments the result gives the minimum and maximum number of eyes with both a fall in vitreous and a rise in structure. These local limits use no terminal constraints from a series.

A separate flag is true when the recorded structural sum rose and a compatible allocation exists with both underlying grades unchanged. This permits one missed structural category per eye only at the **earlier** visit, with vitreous at least 2 there and strictly falling in that eye. It does not depend on the chosen change threshold. This is one explanation under assumptions. It does not measure visibility or assess new injury.

## Amplitude comparisons

Supply positive right and left amplitudes at two visits, in matching units with the same measurement convention. Each value is a decimal string with up to seven integer digits and six fractional digits and maximum 1,000,000. These are software input limits. The three flags per side use the [same-eye, inter-eye and ratio comparisons](../repeat/README.md). Use 0% for a strict decline or 10%, 20%, 25% or 30% for an inclusive shortfall. Exact integer arithmetic protects decisions near a boundary. The reported thresholds are demonstrations only. If sides, signal, units or quality differ, interpretation stops.

## Lab report

Open **Lab report** for a complete fictional example. Nine eyes have an unchanged four-component sum. Six have a clear matched field at both dates. Five of those six have a higher structural grade. Four of the five pass both masked readings. Only one eye has all of these, a falling vitreous grade and two comparable accepted recordings. [The independent check](../window/Independent.md) explains why this says nothing about the frequency of functional loss.

For a local test select **Local animal CSV files**. Use the [two-visit format and limits](../window/README.md), the complete eye roster and original scores. Field reviews and ERG are separate optional files. Omit missing recording rows, retain their eyes, and enter the agreed study days, endpoint and thresholds. Select **Check local files**. Expand **Did the field become easier to grade?** to compare changing visibility by total direction. The final column uses only original measured structural pairs. **Was the ERG measured or non-recordable?** shows recordability and technical quality separately at each date. The [extended ERG template](../window/blank/erg-with-status.csv) supports explicit non-recordable responses without assigning zero. Keep even small aggregate counts on site. **Clear files and results** discards selections and the displayed report. The tool does not edit or delete files on disk. Use a trusted local browser without third-party extensions.

## Checks

[Python](fixtures.py) computes grade-event limits using the change attainable in one eye and the possible overlap of two sets of eyes. A second calculation exhausts 550,625 paired histories and both thresholds. The [Node check](exhaust.cjs) compares the entire 21,060-input grid against the independent result's fingerprint, plus 127 explicit examples. It tests 190 amplitude examples and 6,485 additional comparisons, including large nearly equal products, and rejects 114 invalid cases. [Compact fixtures](fixtures.json) are synthetic.

```text
python -B -S decision/fixtures.py --full
node decision/exhaust.cjs
python -B -S decision/build.py
node decision/test-page.cjs
node decision/test-conditional.cjs
node decision/test-report.cjs
node window/parity.cjs
```

The three decision/test browser checks require Playwright and an installed Chromium. The full [verifier](../verify.py) supplies the Python interpreter to the browser checks. Use `--browser` to include them. The [independent conditional test](conditional.py) enumerates the legal menu options, the 4,332 filled and 681 incomplete combinations, and 8,388 single-field reset checks in the rendered page. The [navigation test](test-page.cjs) checks all 208 displayed budgets against the saved schedules, exact decimal edge cases, errors and five screen widths. The [report test](test-report.cjs) also checks file selection, invalid records, the clear action while a read is pending and network isolation. [Python and JavaScript comparisons](../window/Parity.md) check the aggregate reports and rejected cases. `python -B decision/build.py --write` explicitly rebuilds the single file. Normal verification never overwrites it.
