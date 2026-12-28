# Does the higher structural grade last?

When one eye shows **less vitreous inflammation and a higher structural grade** in two clear views, check the next scheduled view of that eye. Does the grade still exceed the original value by the chosen amount? The [Bristol example](../external/README.md) shows why a sequence of representative images cannot answer this.

## One small validation in an existing archive

Before examining grade changes, select one existing cohort and its original visit schedule. Verify the complete animal and eye roster, laterality, grading scale and comparable retinal field at all visits against the source records. **The CSV cannot check field overlap.** Compare landmarks, orientation and coverage in the archived images. A clear view of a different region does not support this comparison. If comparability cannot be established, stop and report that limitation. Keep visibility, exclusion reasons and image quality distinct. Avoid choosing eyes because all visits have clear views.

Use separate recorded 0–4 grades for vitreous inflammation (V) and structural abnormality (S). In a masked review of existing images, check whether the same feature explains each elevated grade. Preserve an explicit missing row for every missed visit. Lock the grading rules, visibility rules and thresholds before comparing outcomes. Follow the [archive input and quality rules](../archive/README.md) for the same nine columns and schedule. If comparable single-eye ERG amplitudes were never recorded, leave the amplitude blank and mark quality `missing`. The structural check still runs.

## Run locally

From this folder with Python 3.10+ and the sibling `archive/` folder, run

```sh
python -B persist.py synthetic.csv --schedule 0,7,14 --v-drop 1 --s-rise 1 --erg-drop 20
python -B test_persist.py
```

Substitute a local CSV and its own scheduled labels. The commands need no extra packages, network or uploads. Results are aggregate JSON on standard output. Invalid records return code 2. Keep even small aggregates private. Developers can point both commands at a different trusted companion code folder with `--archive PATH`.

**Fictional example.** Three qualifying eye intervals come from two animals. In one animal, left-eye S goes 0→2→1 and right-eye S goes 0→1→0. At a one-point threshold the left retains the elevation and the right falls below it. The other animal has an ungradable next view. Across the three intervals, one retains the elevation on clear views and at most two could if the unknown view also qualified. The two clear follow-ups both come from the same animal.

## How to read the output

For consecutive scheduled visits A, B, C, use the original [archive](../archive/README.md) definitions for A→B. No visit is skipped. Defaults of V down ≥1, S up ≥1 and ERG down ≥20% are illustrative only. Grade thresholds may be 1–4 and the ERG threshold 1–100%. The check needs only clear structural grading at C. It places no condition on V or ERG at C.

The `same-eye-persistence-v1` report lists the schedule, thresholds, animal, eye and row totals. `all` and `by_interval[].counts` give **[eye intervals, distinct animals]** for each category. Each interval lists `start`, `end` and `next` (null for the final pair).

| Counts | Meaning |
|---|---|
| `clear_both` | Clear at A and B with both grades observed twice, V fall and S rise meeting both thresholds. Matches the archive's `by_visibility.clear.both`. |
| `no_next`, `eligible` | Of those pairs, no C scheduled or C scheduled. With a two-visit schedule there are no eligible follow-ups. |
| `next_clear`, `next_partial`, `next_ungradable`, `next_missing` | Visibility at C among eligible intervals. A partial view remains uncertain here even if it has a structural grade. |
| `retained`, `below` | Among clear C views, S(C) − S(A) reaches the rise threshold or falls short. The reference is A. |
| `retained_upper` | Union of retained and all eligible intervals without a clear C. |
| `retained_assessable`, `retained_unknown` | Among retained intervals, ERG on A→B was assessable or unavailable for a relative comparison. Two good readings and a positive A amplitude are required. |
| `retained_joint` | Of the assessable retained intervals, the A→B ERG fall also met the percentage threshold. This does not test persistence of ERG loss. |

Show `retained / next_clear` alongside the range from `retained / eligible` to `retained_upper / eligible`. This assigns every uncertain next view first below and then above threshold. It makes no assignment to an unscheduled follow-up or an unreadable initial pair. Empty denominators are unavailable. Inspect individual windows when visit gaps differ. Eye intervals overlap and animal counts cannot be added across categories. A retained grade can reflect newly visible old damage or different lesions. A falling grade can reflect grading variability. Neither result establishes a mechanism, permanence or a functional prognosis.
