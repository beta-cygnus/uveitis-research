# Would a stable total hide a change in the same eye?

A research group can run this check on **one existing report, one pair of consecutive visits and the full eligible eye roster**, without sending us any records. Choose a comparison that could change what appears in a report. Record the decision in the [review form](../Review-plan.md) and follow the [protocol](Protocol.md). Confirm the original experiment, visit schedule, side labels and scale first. If a lab already reconciles these endpoints and the result would change nothing, stop here.

## Try the fictional example

Open [Validation.html](../Validation.html) locally and choose **Lab report**. The [browser instructions](../decision/README.md) cover the fictional study and optional local files. [Independent SQL verification](Independent.md) checks the denominators and [cross-language tests](Parity.md) compare the two implementations.

To reproduce the numbers with Python 3.11+ and the standard library, run these commands from the project root.

```text
python -B window/report.py window/fictional --days 7,14 --endpoint DARK_B
python -B window/test_report.py
```

The **invented** 16 eyes belong to eight mice. The example includes one missing visit, one lost view, a mismatched image code, a field change, reader disagreement and poor recordings. It illustrates why a report needs several denominators. No result in this example describes a real study.

| Successive requirements in this example | Eyes | Distinct mice |
|---|---:|---:|
| Four fundus components available twice, unrounded sum unchanged | 9 | 6 |
| Also a clear, matching field at both dates | 6 | 4 |
| Also a higher structural grade | 5 | 4 |
| Also a comparable clear field and two masked readers each seeing a rise | 4 | 3 |
| Also a lower vitreous grade | 3 | 3 |
| Also two comparable accepted ERG recordings | 1 | 1 |
| Also a same-eye ERG amplitude fall of at least 20% | 1 | 1 |

Without the matching-field requirement, eight of nine stable totals had a higher structural grade. Only five of the six matched clear pairs did. Four of those five rises had independent corroboration.

**Do not interpret the final row as one out of three confirmed declines in function.** Two of the three have inadequate functional evidence. Across *all* total directions four eyes have a corroborated structural rise with a vitreous decline. One meets the ERG criterion and the other three have an absent recording, a different endpoint or poor quality.

Among the nine eyes with a vitreous decline, four had a corroborated rise, two failed at least one observed requirement and three were unresolved. In six eyes with measured vitreous grades and no qualifying fall, the corresponding counts were one, two and three. Treat unresolved review statuses as possible passes or failures. The resulting difference in proportions ranges from **−2/9 to +11/18**. These bounds span both directions. The one-animal deletion envelope runs from −17/40 to +3/4. This illustrates a selection problem, without estimating an effect.

## Prepare an authorized local extract

These tables use a separate roster. A missing ERG is represented by an omitted recording row. Use only directly observed grades. Leave filled, carried-forward or unverifiable grades blank in the analysis copy and preserve the original values separately. An integer alone cannot prove a grade was observed. The [full-schedule tool](../archive/README.md) uses a different table with a missing-quality flag. Never feed one format to the other.

Use copies of the [blank headers](blank/) in a separate approved local folder. Do not put private files under version control or send them here. One animal can contribute both eligible eyes. Keep original dates and source identifiers locally. Use unrelated animal codes only. A stable cross-file code is needed for each subject, eye, photograph or scan bundle, region, and per-eye trace. The sample keys are invented. Never use this tool for patient data.

* **[roster.csv](blank/roster.csv)** is mandatory. Include each eligible eye once even if both visits are missing. The fields are one study code, an animal code and L or R. Compare the counts with a separately verified study roster. The software cannot detect an omitted animal or prove that a source code is correct.
* **[scores.csv](blank/scores.csv)** is mandatory. One row per available eye and study day. Supply `scan` for the original fundus acquisition or bundle. Keep vitreous separate, 0–4, higher worse. Enter the original disc, vessel, tissue and structural grades as 0–4 or use 5 only for a rubric denoting loss of view. [Bradley et al., Table 1](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2021.630022/full#T1) allow a 0–20 summary including code 5. Here that component stays unmeasured and a sum requiring it has unknown direction. Keep the originally reported summary separately. Empty grades are allowed. No rounding or retrospective conversion from the [Auckland to Bristol scale](../bridge/Domains.md). A vitreous score can stand alone if a separate observation supports it.
* **[views.csv](blank/views.csv)** is optional. Record the same acquisition key and the preselected common anatomical region. Use a matching region code only after independently verifying coverage of the complete field or image bundle required by the grading rubric at both dates. A small clear crop cannot substantiate a whole-eye grade based on retinal area or lesion count. Record incomplete coverage as partial and review the crop separately. A blank region withholds confirmation. Record `clear,none` or a view of `partial` or `lost` with reason `media`, `detachment`, `technical` or `unknown`. These are independent judgments. Enter `yes` for masked only if the two readers independently assessed the original field without seeing group, prior grade or each other's result. Otherwise use `no` or `unknown`. Keep reader identities consistent across dates. Both grades must be integers 0–4 or blank. Leave them blank on lost views.
* **[erg.csv](blank/erg.csv)** is optional. Use one provenance code per eye trace, a single agreed endpoint code covering acquisition, adaptation, stimulus and wave, amplitude magnitude in µV, and `good`, `poor` or `unknown` under a documented technical acceptance rule. A plain eight-column file requires a numeric amplitude on every row. Enter a recorded zero only if real. Omit absent recordings. An initial zero makes a relative decline undefined. A pair lacking compatible, accepted numeric measurements cannot support a measured drop. The endpoint option is required even without recordings. Use `NONE` only with no ERG rows (file omitted or header only).

* **[erg-with-status.csv](blank/erg-with-status.csv)** is an alternative header for the same ERG file. For command-line use, save it as `erg.csv` instead of the plain file. In the browser choose it as the ERG input. Populate the last column on every row. Use `measured` with a number, `nonrecordable` with a blank amplitude only when the source explicitly identifies an undetectable response, or `unavailable` with a blank amplitude and poor or unknown quality for a documented attempt without a response verdict. A non-recordable response can coexist with any quality label. Do not interpret the reason from the flag. If a test is absent, leave out that row and keep the eye on the roster. [Why recordability matters](../validation/animal/recordability.md).

Use the exact headers. Use unquoted ASCII with LF or CRLF, no spaces or empty lines, codes of 1–40 letters or digits with optional underscore or hyphen after the first character. Codes are case-sensitive. Days are integers 0–999999 without leading zeros. Amplitudes allow up to eight digits before a decimal point and up to six after it. No sign, grouping or exponent is accepted. Maximum 25,000 eyes and 6,000,000 bytes per file. No record can occur outside the roster, schedule or study. Conflicting or repeated acquisition keys across eyes or dates and duplicate rows are errors. Missing visits remain in the denominator. Multiple eligible acquisitions require a prespecified source choice.

Use `--v-drop` and `--s-rise` for minimum grade changes 1–4, and `--erg-drop` for 1–100 percent. The examples use 1, 1 and 20 respectively. These are test values with no calibrated meaning. The two specified days must be consecutive on the original schedule. This check cannot tell if an intervening visit was omitted. For more than two dates use the [schedule checker](../archive/README.md).

## Read the aggregate output

The current JSON schema is `one-window-v2`. Both the earlier numeric input and the optional status column are supported. The report contains no identifiers, filenames or individual rows. A small count can still be sensitive. Keep the results on site. The order of input rows does not matter. Counts are **[eyes, distinct animals]**. Animal counts overlap across categories. Never add them.

1. Check `roster`, `source_rows`, `absent_rows`, `source_code_5`, `independent_view_loss` and `impaired_reasons` first. A source loss and an independently lost view can differ. Impaired causes can overlap. Examine discrepancies at source.
2. Under `fundus`, compare lower, stable and higher totals with unknown totals separate. Under `without_structure`, repeat the calculation with disc, vessel and tissue alone. Under each direction, `clear_pairs` counts comparable clear fields, `clear_structural_pairs` counts those with two usable original structural grades, and `clear_rises` counts the threshold rises among the latter. [Visibility changes](Visibility.md) are separate for impaired-to-clear and clear-to-impaired fields. `also_v_fall` is among corroborated rises. `qualified_on_v` counts comparable accepted recordings in that subset. `all_three` adds the qualified ERG drop. A total containing structure is mathematically coupled to the structural outcome.
3. Under `vitreous`, `fall` qualifies, `other` has measured V but falls short, and `unknown` lacks a V pair. `clear_structural` gives recorded structural changes in the subset with matching clear fields. View precedence is missing evidence, mismatched acquisition, lost view, unmatched field, then partial or clear combinations. A reader result requires two matching clear fields, two masked assessments at each visit and complete reader grades. A split is disagreement. With one incomplete reading, the panel stays incomplete. A fully observed masked reader below the threshold still rules out unanimity for a matching clear field. A completed negative result in any required component rules out corroboration. Otherwise an incomplete component stays unresolved.
4. Recording precedence is missing, different endpoint, poor, unknown quality, non-recordable, zero baseline, then qualifying drop or no drop. Review `trace_status` by visit to retain overlapping exclusions. Its two entries count rows on the earlier and later day by recordability and technical quality across all endpoints. Each count is one recording row. Add the omitted visits when reconciling to the full roster. `recording_on_corroborated` separates an untestable recording from a negative result. Inspect `vitreous.fall.corroborated_and_erg_drop` for the combined test. Other strata do not meet the vitreous criterion.
5. The `sensitivity` section assigns unresolved structural corroboration first zero, then one within each measured-V group. Subtract the upper comparator proportion from the lower fall proportion, and conversely. Only fully known status is fixed. This broad administrative range need not be attainable on a given grade scale. It is neither a confidence interval nor an imputation. Omit each mouse with all its eyes and report the envelope across defined comparisons. Empty denominators give `null`. Unknown V falls are outside this contrast.

A finding survives this screen only as a recorded same-eye change. A masked pair can reflect different lesions or previously obscured findings. No change in biological injury, cause, treatment efficacy or disease risk can be inferred from this check alone.
