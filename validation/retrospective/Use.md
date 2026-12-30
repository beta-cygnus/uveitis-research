# Review one existing two-visit comparison

[Download the single offline page](https://raw.githubusercontent.com/beta-cygnus/uveitis-research/main/Review.html) · [Project copy](../../Review.html) · [Checked Oxford example](grades/sourd/Selection.md)

**Begin with a report sentence that could change.** For example, “The b-wave decreased in eyes with paired local scans.” Before reviewing results, specify a response, two dates, the area to be compared, the unit of assignment and the rule for accepting a trace. If the archive lacks that definition or the original eye labels, stop at a descriptive audit.

The [Kiel behavioural series](kiel/README.md) illustrates why the reference date and test availability matter. Keep behavioural acuity and contrast out of the ERG columns. A composite fundus score cannot be entered as an independent inflammation grade.

## A three-minute walkthrough

1. Save [Review.html](../../Review.html) and open the saved file in a modern browser. It works without a server. The Oxford page shows actual printed measurements for two primates, both eyes. Switch between DA10, DA3 and LA3. Look at the change in trough depth alongside the b-wave and the estimated peak. An eye-level recording cannot localize a lesion.
2. At DA10 compare **All ERGs** with **Both local fields**. The mean b change moves from −2.25 to +1.75 µV when the eye without both initial fields drops out. The observed recordings have not changed. The two summary signs are fragile to the choice of repeat. **Central OCT** keeps all four eyes but cannot supply a missing local field.
3. In **Review a table**, load the fictional example. Review the whole denominator, the two scan subsets, animals shared across subsets, sensitivity to weighting and the number of animals contributing to each comparison. Choose one structural direction based on the question, before examining your own records.
4. Separate **all reported** from **accepted** recordings. Compare Δb and ΔP with and without the two-scan rule within each disease group. A direction reversal when scans are required is a different result from an opposite sign confined to excluded eyes. If there are no accepted traces, keep the comparison descriptive.
5. Check the group-specific structural results and visibility limits. Even perfect field availability cannot protect against a changing mix of groups. [Four hand-checked examples](tool/Guards.md) show why the distinction matters.

The page makes no external requests or application storage writes. It has no file upload. Use coded data in a permitted local browser without third-party extensions. The browser, clipboard, print destination and operating system remain outside the page's control. A printout omits pasted rows and identifiers but still contains potentially sensitive small counts. Review it locally. Do not paste identifiable observations or commit private records to the repository.

## A separate autoimmune uveitis comparison

In **Kiel EAU** the same [eight mouse eyes](kiel/README.md) contribute throughout. Compare day 18 first with day 13 and then day 10. The day 13 to 18 fundus grouping stays fixed. Choose **Omit any one** to show the [range of four whole-mouse exclusions](kiel/Behavior.md). Read the contrast comparison twice, treating failures as unordered or as worse than all measured results. **Allow a floor** varies the lowest printed level. This is a [sensitivity analysis of detection limits](kiel/Contrast.md). It does not turn failed tests into measured thresholds. The printed medians comparison always uses days 13 and 18 and is labelled separately.

## One row per eye in a preverified interval

Use a plain comma-separated table, one exact header and one response per run. Extra columns and quoted CSV are unsupported. Use the built-in templates. Preserve incomplete rows for the denominator. Columns ending in 0 and 1 refer to the earlier and later measurements. Units must be consistent. The tool cannot discover a side swap or a different field mislabeled with the same code.

```csv
group,unit,animal,eye,a0,b0,a1,b1,scan0,scan1
```

| Column | Meaning |
|---|---|
| group | A or B. Use A alone for a single roster. Contrasts are B minus A. Do not split one animal between groups. |
| unit | Actual allocation cluster such as a cage. An observational review can use the subject as the grouping unit. One unit per group does not identify a treatment effect. |
| animal, eye | Reusable study-wide code and L or R. An animal belongs to one unit. Keep both eyes when available. Never infer eye identity from position. |
| a0, b0, a1, b1 | Signed nonpositive a and positive trough-to-peak b in µV. Blanks indicate unavailable values. A recorded zero a must be verified as a measurement. A zero or negative b is unsupported and needs source review. |
| scan0, scan1 | Did the scan meet a predefined availability rule? Use 1 for yes, 0 for no and ? for unknown. These do not score clarity. |

The extended header adds the fields needed for a joint review.

```csv
group,unit,animal,eye,a0,b0,a1,b1,scan0,scan1,i0,i1,s0,s1,early,matched,v0a,v0b,v1a,v1b,trace
```

| Additional columns | Meaning |
|---|---|
| i0, i1 | Separate inflammation assessments on one scale, with higher values indicating more. Use blanks for missing grades. A composite score cannot stand in for separate inflammation and damage observations. |
| s0, s1, early | One structural grade or measure for the same field. The optional early value checks the impact of using a prior reference. The review counts increases or decreases as selected. Thickness change has no universal damage direction. |
| matched | Verified field match, using 1, 0 or ?. |
| v0a, v0b, v1a, v1b | Independent masked readers a and b, each assessing visibility for this particular question at both dates. Use 1, 0 or ?. If masking, reader independence or gradability is unknown, use ?. An obscured region is not a recorded absence of a lesion. |
| trace | Use 1 only when the two traces are accepted and compatible in eye, stimulus, timing, adaptation, measurement reference and acquisition. Use 0 when rejected and ? if unverified. |

## How the comparisons work

* Average eye changes within animal and then average animals equally. The separate unit-weighted calculation first averages animals within each represented unit. One-animal deletion bounds skip deletions that empty a group. They omit measurement uncertainty. A missing contrast is displayed as a dash.
* The electrical analysis retains complete non-rejected amplitudes, with the unverified count shown separately. It compares all reported, both scans present and the omitted subset. An animal can contribute to each subset with a different weight. The assigned groups, side and unit keys remain fixed.
* The structural comparison uses complete grade pairs and strict directions. A tie in inflammation counts as a non-fall. Show all eligible eyes first, then animals with only one falling eye. The two discordant structural outcomes within that subset are the most informative about direction. A second reference date also changes the interval. The date comparison retains every row with both grade pairs and the earlier value, including unverified or mismatched fields. Verify earlier field alignment and readability separately before interpretation.
* For visibility limits, use every eye with known inflammation change. Count structural events in complete, comparable fields. Unknown structural results and fields without verified comparability can each contribute zero or one. Subtract the largest possible non-fall fraction from the smallest fall fraction for the lower endpoint, and reverse for the upper. Eyes with missing inflammation lack a group and stay outside these limits.
* **Full criteria** requires complete measurements, 1 at both scan dates, matched field, four positive independent readability flags and accepted traces. The triple count describes a fall in inflammation, a change in the chosen structural direction and a fall in b. It does not test independence, localize a functional effect, adjudicate tissue injury or close a project validation requirement.

## Reproduction

The [worksheet checks](tool/Cases.md) include malformed inputs, hand calculations, exact decimal cancellation, omitted animals and 880 deterministic synthetic evaluations in two directions. From this folder run `node tool/qa.cjs`, `python -B -S tool/replay.py --node` and, with Playwright and Chromium available, `node tool/browser.cjs` and `node tool/guard.cjs`. The optional environment variable `OCT_CHROME` selects a local browser executable.

The [source replay](tool/replay.py) accepts the original revised [Melbourne workbook](https://ndownloader.figshare.com/files/43121452) via `--book FILE`. It replaces participant IDs in memory, reproduces [+1.17, +2.20 and −1.55 µV](Coverage.md), and emits no individual records. Optional `--foci S1.pdf S2.pdf` with pypdfium2 checks the [24-eye tables](foci/Matched.md). It tests both binary encodings of the disputed side labels privately, obtaining the same 6/11 versus 6/11 paired result, and verifies that none satisfy the full criteria. This is a software test. Do not supply invented sides in a research comparison.
