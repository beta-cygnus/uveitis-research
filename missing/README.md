# When the structural view is lost

**How many measured vitreous declines were excluded by requiring a readable structural grade?** The [main archive check](../archive/README.md) needs V and S at both visits. This separate check keeps every qualifying fall in measured vitreous grade V, even if structural grade S was ungradable. It then asks what counts of S rises are compatible with a hypothetical grade at each unreadable visit. There is no estimated miss rate.

Use only existing, approved animal records with fixed linkage, comparable fields, one cohort and its original schedule. Preserve an ungradable view as blank S. Retain V only when that separate reading is independently supported. Never infer V from a loss-of-view code. An entirely missing imaging visit lacks V, so it interrupts the chain.

**A category must be meaningful.** An ungradable visit might have no meaningful structural score, particularly with detachment, loss of the field or a change of scale. In that case report the measured counts and exclusions alone. The bounds are mathematical sensitivity limits, with no recovered grades, injury dates or functional estimates. The software flags intervals with ungradable detachment. It cannot decide whether a grade would make sense. A visible grade 4 is different from a lost view.

## Fictional example

From this folder with Python 3.10+ and the sibling archive module, run

```sh
python -B missing.py synthetic.csv --schedule 0,7,14
python -B test_missing.py
```

The [three fictional eyes](synthetic.csv) belong to three animals. Require V down at least one category, S up at least one and a measured ERG amplitude decrease of at least 20%. These are illustrative thresholds only.

| Eye | V | S | ERG | Result |
|---|---|---|---|---|
| A | 4 → 3 → 2 | 0 → ? → 1 | 100 → 80 → 64 | For every integer 0–4 in the middle, exactly one window rises. Both have reliable ERG declines. |
| B | 3 → 2 → ? | 2 → 2 → 2 | 100 → 95 → 90 | One measured V fall, no S rise. The other window lacks V. |
| C | 2 → 1 → 0 | 0 → ? → 0 | unavailable | Zero or one rise. Neither window supports a functional comparison. |

Only **one** of the five measured V falls has S recorded twice. It shows zero rises. Across all five falls, the model requires **at least one rise and permits at most two**, spanning one or two animals. Exactly one of the three windows with reliable ERG comparison combines an S rise with the specified ERG fall. No particular window in A can be identified. Complete cases alone can miss a pattern. This constructed example cannot quantify selection bias in a real study.

Change `--v-drop` or `--s-rise` to an integer 1–4, or `--erg-drop` to an integer 1–100. Pass an explicit `--schedule` and use the [exact input rules](../archive/README.md). Both commands support `--archive DIR` for a trusted companion code directory. Output is aggregate JSON on standard output. Nothing is written or uploaded. Keep small aggregates private.

## Read the report

Schema `same-eye-missing-v1` gives schedule, thresholds, animal, eye and row totals. Within `all`, each entry is **[eye-windows, distinct animals]**. Animals can occur in several rows and supply multiple intervals. Only adjacent scheduled windows count, with no skipping. Empty denominators are unavailable.

| Fields in `all` | Scope |
|---|---|
| `scheduled`, `v_unavailable`, `v_measured` | All scheduled windows, then the split by whether V is absent at either end or available twice. |
| `v_drop` | **Primary denominator.** Measured V falls reaching threshold, regardless of S. All remaining fields refer to these windows. |
| `gradable`, `ungradable`, `ungradable_detachment` | S observed twice or unavailable at either end. The last counts the subset with an ungradable S attributed to detachment. |
| `erg_assessable`, `erg_unknown`, `erg_drop` | Two good amplitudes and positive earlier amplitude, or an unusable comparison. The last counts only reliable falls reaching the threshold. A relative fall from zero is undefined. |
| `observed_rise`, `observed_joint`, `observed_unknown` | S rose as recorded. The latter two count rises with a reliable ERG fall or an unusable comparison, respectively. A usable ERG without the specified fall is neither. |

Under `bounds`, the three targets are `rise` among all V falls, `joint` with a measured reliable ERG fall and `unknown` with unusable ERG. Each reports `min_windows`, `max_windows`, `min_eyes`, `max_eyes`, `min_animals` and `max_animals`. An unknown ERG comparison never becomes a measured fall. Do not add the bounds. For example, if only A's last amplitude were missing, the single rise could occur in a reliable or an unknown interval. Each group could separately attain one, while both together still have exactly one.

## Why the bounds are sharp

Keep all observed S fixed, including partially visible grades. At each ungradable visit allow 0–4, reusing one category across both neighboring intervals. For each target and possible last grade, extend each earlier state by one if the selected window meets the S threshold and by zero otherwise. Keep the minimum and maximum over those paths. These counts are attainable because subsequent decisions only require the most recent grade. Two successive four-category rises can never both occur in one eye on a 0–4 scale.

No choices are shared between eyes. Sum the eye bounds for windows. An eye or animal must contribute when at least one of its eye minima is positive and can contribute when at least one maximum is positive. The [tests](test_missing.py) independently enumerate 200 small fictional archives and check bilateral counting, missing visits, thresholds, exact decimal boundaries and a 128-visit schedule. The [plan](PLAN.md) separates this question from [rereading observed grades](../intervals/README.md).

**Decision.** If exclusions could change whether a pattern spans multiple animals, review original coverage and grading before relying on the complete cases. An input with no measured V falls gives no information about this conditional question. Missing V, noncomparable fields and absent ERG remain unresolved.
