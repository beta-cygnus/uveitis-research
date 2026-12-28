# How much can one missed category change a whole-score conclusion?

**It matters where the error is.** In the [six-mouse comparison](README.md), one of 12 weekly declines in total score included a rise in the recorded structural grade S. A single earlier under-reading can erase that example. A different under-reading can also create an example, even when neither displayed total changed. Reviewing only the apparent exceptions misses this second possibility.

## Three exact stress cases

Correct one eye by one structural category at one visit. Allow it only if the corresponding vitreous grade V is at least 2. The recorded S maximum is 3 and the hypothetical corrected maximum is 4. These assumptions are tests. There is no visibility measurement in these curves.

| Location of hypothetical missed grade | What changes at the bilateral level | Intervals with rising S among falls in total |
|---|---|---:|
| None | As plotted | 1/12 |
| M6, week 5 | S of 1 → 2 becomes 2 → 2. Total 23 → 21 becomes 24 → 21. | 0/12 |
| M4, week 9 | S of 4 → 6 becomes 5 → 6. Total 39 → 39 becomes 40 → 39. | 2/13 |
| M1, week 7 | S of 2 → 2 becomes 2 → 3. The total still falls by one. This requires a later missed grade. | 2/12 |

The complete set under **at most one** such error is 0/12, 1/11, 1/12, 1/13, 2/12 and 2/13. Sixty mouse-weeks allow some qualifying eye. Only M6 week 5 can erase the original alert. Eight locations can create one. The full-score denominator alone may also change. Omitting the three intervals touching the disputed M6 grades leaves an observed 0/11 and a one-error maximum of 1/11.

**If the question is specifically about improved visibility**, examine earlier misses. Seven of the eight new single-error alerts require a **later** miss despite a falling bilateral vitreous score. The one earlier miss that creates an alert is M4 week 9, at a tied total. Correcting both eyes at week 9 instead can flatten S entirely. In contrast, in the [forced M4 weeks 7–8 example](../model/README.md), correcting a single earlier grade flattens S while the total still rises by one. The visibility explanation for that specific example survives the broader information.

## Stressing the assumptions

The following counts are bilateral weekly events. Each row allows all placements within the stated error budget. The sharp ratio bounds account for the denominator change. Each bound may use a different history.

| Assumption | Possible full-score falls D | Possible joint events N | Attainable N/D extremes | S rises among the 23 vitreous falls |
|---|---:|---:|---:|---:|
| One error at most | 11–13 | 0–2 | 0/12 to 2/12 | 6–8 |
| Up to three | 10–15 | 0–4 | 0/14 to 4/12 | 4–10 |
| Up to nine | 8–19 | 0–9 | 0/18 to 9/12 | 0–16 |
| Any number with V ≥2 | 8–20 | 0–10 | 0/20 to 10/12 | 0–20 |
| Any number with V ≥3 | 11–17 | 0–8 | 0/16 to 8/13 | 2–16 |
| Errors can change only with a same-direction V change in that eye | 11–18 | 0–9 | 0/18 to 9/13 | 0–19 |

The most permissive rows include errors at later visits and changes between eyes moving in opposite directions. They are deliberately broad. A larger upper limit does not estimate the number of new disagreements. The [original strict analysis](../model/README.md) required the corrected structural grades of both eyes to remain flat over each selected interval. The table above merely counts whether a bilateral rise survives. The two questions have distinct interpretations.

**A useful algebraic limit.** Write X for the sum without S. A falling corrected total and a rising corrected S require the drop in X to equal the drop in total plus the rise in S. This makes a two-point fall paired with a two-point S increase impossible here under the primary V ≥2 allowance. It would need X to fall by four or more. Only two intervals meet that first screen. Their S changes are −1 and 0. In the former even two extra later points fall short. In the latter the later V totals 2, so two eyes cannot both qualify at V ≥2. The relaxed V ≥1 test does permit that event.

**Dependence on the fellow eye.** The [independent calculation](vcheck/README.md) asks what happens if the two V scores cannot move in opposite directions. Under the direction rule above, that extra assumption reduces the maximum from 9/13 to 2/13. The 2/13 maximum takes only one earlier miss at M4 week 9. An [independent chart of anterior clinical grades](../flip/README.md) shows that opposing changes do occur in another form of animal uveitis. It cannot tell us how often the vitreous grades diverged in these mice.

## Reproduction

[Plan](Visibility-plan.md) · [All 392 settings](visibility.csv) · [Earlier corrections](earlier.csv) · [Locations changing a decision](single.csv) · [Implementation](visibility.py)

Run `python -B components/visibility.py` to verify the tables. For each eye the offset is zero or one. Its eligibility is determined before forming bilateral totals. The algorithm carries V and offsets in both eyes when a direction constraint is active. With no such constraint, only the total offset matters. Both versions preserve the same correction at shared visits. At each ending state keep the least cost for each combination of D, N and the number of original joint events retained. Combine mice by adding counts and costs. The limit of 144 is equivalent to allowing every eye-visit. The code also checks earlier-only, unchanged S in each eye locally with V falling in each corrected eye. An earlier S correction also increases the earlier total. There is no correction to the other five grades.
