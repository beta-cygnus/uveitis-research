# Would a second OCT line change the report?

**Use this only for a claim that could change.** If a report already reconciles both lines or describes only the horizontal line, stop. Otherwise check one authorized mouse archive, one experiment and two prespecified days. A visible vertical finding can qualify an apparent disappearance on the horizontal line. The orientations sample different tissue. Neither answers whether tissue damage progressed or retinal function recovered.

[Clinical research context and rationale](../Impact.md) · [Blank CSV](blank.csv) · [Fictional CSV](synthetic.csv)

For the thesis question, prefer **days 21 and 35** only if the authorized archive has those same eyes at both visits. The fictional file below uses 14 and 21 to demonstrate a different, earlier comparison. Supply the days from the intended analysis and do not mix intervals.

A later vertical exception does not require an earlier vertical view. A verified region identifies a single usable later view even if the earlier view is absent. The comparable vertical count measures eligibility alone. This screen cannot distinguish a persistent finding from a newly visible one or estimate sensitivity across the roster.

## Try it locally

From this folder, with Python 3.10+ and no packages, run

```text
python -B -S pilot.py synthetic.csv --days 14,21
python -B -S test_pilot.py
```

**Fiction only.** Among 12 eyes in six mice, eight eyes in four mice went from visible to absent horizontally. On the later vertical line, three were positive, one negative, one uncertain, one disputed, one inadequate and one missing. Of the three positives, one was already noted and one lacked an original decision. Only **one** was confirmed as a missed finding in this invented review.

Substitute a local CSV and the actual ordered days. Add `--json` for machine-readable aggregate counts. The JSON includes study days and a flag for the supplied fictional marker. An absent marker does not certify the source or confirm that any observations are real. The program reads one file, prints no identifiers and writes no files. It has no network access. Keep small counts and the key local. Errors exit with code 2.

## Prepare the file

1. **Freeze the denominator first.** List all eligible eyes before inspecting outcomes. Use a copy of the blank header. For each eye supply four rows in any order, H and V on each day. Keep absent views. Resolve duplicates from the source by a rule fixed before review. A wholly omitted eye or a plausible but wrong image code cannot be detected by software.
2. **Record readings before reviewing the original decision.** Use consistent readers A and B on independently shuffled images. Keep the original component scores separately. The [fundus and ERG audit](../../../window/README.md) and [longitudinal grade audit](../../../archive/README.md) answer different questions.
3. **Reconcile exceptions locally.** Count only a documented oversight that changes an overbroad statement as added. Never infer one from a blank record.

| Columns | Input |
|---|---|
| `study,animal,eye,day,line` | One study, coded mouse, L or R, scheduled day, H or V. H is always the first orientation. |
| `image,region` | Unique code per original line. Use the same region code within an orientation only after confirming matching landmarks and coverage. Leave region blank if unverified. H and V need not share a region. |
| `masked,hyaloid` | Each is `yes`, `no` or `unknown`. Masked yes requires independent readings blind to day, group, prior score and each other. Flag a hyaloid remnant. If it cannot be distinguished from infiltrate, use an uncertain call. |
| `view_a,call_a,view_b,call_b` | Each reader uses `clear` with `visible`, `absent` or `uncertain` for vitreous infiltrate. Use `inadequate` for insufficient visibility or `unread` for no assessment, with the call blank. Preserve partial observations separately. |
| `prior` | Required only on the later V row. Leave blank everywhere else. See codes below. |

For a **missing image**, leave all eight fields from `image` through `call_b` blank. Keep the key and the applicable prior code. Codes are case sensitive. Study, animal, image and region use 1–40 ASCII letters or digits, with hyphen or underscore allowed after the first character. Days are integers 0–999999 without leading zeros. Use unquoted ASCII CSV, LF or CRLF, no spaces or extra lines. Limit 10,000 eyes and 6,000,000 bytes.

**Prior codes** describe the local audit of the original eye-level interpretation. Use `noted` if already recognized, `limited` if no wording change is warranted, `pending` if reconciliation is open and `unknown` if there is no usable original decision. Use `missed` only for a confirmed previously overlooked exception after resolving possible artifacts. The program checks that the readings qualify. It cannot confirm the original decision.

## Read the denominators

* Counts give eyes and distinct mice per row. Mice can appear in several rows. File gaps are shown for the earlier (0) and later (1) slots. An H or V pair needs two verified, matching regions and clear, masked, concordant calls on both dates. Equal calls across dates are retained.
* `horizontal` partitions the roster. `late_V_after_H_loss` partitions only H visible-to-absent eyes. A loss here means apparent disappearance of infiltrate. If multiple problems occur, the first applicable label wins in displayed order.
* `exceptions` counts a positive later V even when earlier V is absent. Only the comparable V subset supports comparing that orientation over time. Hyaloid flags cover either H or later V. A present flag takes priority over an unknown flag.
* `prior_among_exceptions` partitions those later positives. **Stop** if no statement could change. With no original decisions report view discrepancies only. With failed linkage or inadequate visibility report coverage for those records only. Never interpret a missing view or a zero count of verified misses as proof of absence.
