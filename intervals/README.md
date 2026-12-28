# One grade per eye per visit

A correction can remove a structural rise from one week and create it in the previous week. **Count the whole sequence again.** This offline check asks how many same-eye structural rises remain compatible with the record if partial visibility can hide up to a chosen number of categories. A second option allows reader uncertainty in either direction. Nothing here estimates how much was actually missed.

## Try the fictional example

From this folder use the standard library with Python 3.10+ and the sibling [archive reader](../archive/README.md).

```sh
python -B linked.py synthetic.csv --schedule 0,7,14
python -B linked.py synthetic.csv --schedule 0,7,14 --hidden 2
python -B linked.py synthetic.csv --schedule 0,7,14 --hidden 1 --reader 1
python -B test_linked.py
```

In the [constructed example](synthetic.csv), the measured vitreous grade V falls at all six windows. The structural grade S rises in four. Assume a partial view can hide at most one category, keep clear grades fixed and require changes of at least one category.

| Fictional eye | Recorded S | What can change |
|---|---|---|
| 1 | 0 → 1 → 2, all partial | Either rise alone could disappear. Eliminating both would require the first grade to be at least 2. One rise must remain. |
| 2 | 0 → 0 → 1, only middle partial | Changing the middle grade to 1 erases the original rise but puts a rise one window earlier. |
| 3 | 1 → 2 → 2, only first partial | A single missed category can erase the rise without creating another. |

Of the **four recorded rises**, at least **one** has to survive in its original window. Across **all six windows**, at least **two** rises must remain. These answers address different questions. With a limit of two hidden categories at partial views, only one rise is required overall. With an additional one-category reader allowance in either direction, even at nominally clear visits, none is forced.

Three of four recorded rises also met the illustrative 20% measured amplitude drop criterion. At least one of these joint events survives the one-category, partial-only model. The local [persistence check](../persistence/README.md) asks a different question about the immediate next scheduled visit, with a clear structural grade required for confirmation. The [Auckland simulation](../model/Simulation.md) has bilateral sums and no visibility flags. It cannot be used as this check's input.

## How to read the output

The input, schedule, visibility and quality rules are identical to the [same-eye auditor](../archive/README.md). Set the same `--v-drop`, `--s-rise` and `--erg-drop` thresholds. Define `--hidden` and `--reader` as integers 0–4. Defaults are 1 and 0. With hidden allowance h and reader allowance g, consider each integer S* in

```text
max(0, S − g) … min(4, S + g + h × 1[view is partial]).
```

S* is an alternative grade. A clear view and g = 0 anchor the reading. No offset is estimated from V, and no irreversible trajectory is required. No grade is imputed at a lost or absent visit. The V, ERG and visibility records are held fixed. If those records or field comparisons are unreliable, the calculation cannot address the corresponding bias.

* `any_rise` counts S* rises among eligible measured V drops. `with_erg_drop` also requires a reliable ERG pair with the specified measured fall.
* `retained_rise` and `retained_with_erg_drop` restrict eligibility to windows that already met the recorded structural rise criterion. Here retained means surviving a grade correction in **that window**, with no later visit implied.
* `eligible` gives the fixed number of windows being checked, and `recorded` counts the original events in them. The lower and upper counts report windows, eyes and distinct animals. `min_changed_at_min` counts the fewest changed eye-visits needed to attain that row's minimum number of events. Different rows may require different corrections. Avoid dividing by an empty denominator or interpreting dependent windows as independent samples.

For each eye, carry forward the lowest and highest event counts for each attainable last grade, breaking minimum-count ties by the fewest changed visits. Every adjacent comparison reuses that same grade. Since there is no shared error budget or animal-wide correction rule, add counts over eyes. An animal is necessary if any of its eyes must contribute and possible if any eye can. The tests include exhaustive enumeration over 380 random short schedules, a 128-visit history, bilateral clustering, gaps, ceilings and equality with the original auditor at zero allowance.

Run only on approved local data. The program returns aggregate counts. Keep even small counts local unless cleared for release.
