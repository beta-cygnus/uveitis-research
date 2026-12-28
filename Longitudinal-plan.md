# Bristol archive review · Full schedule

Use **Check records** in [Explore.html](Explore.html) with [Columns.csv](Columns.csv) for this form. For two visits in **Lab report**, use the [two-visit form](Review-plan.md) and [its different files](Columns.md).

**Local working copy.** Use existing, authorised animal records. Keep pseudonyms, images, this form and small counts in the approved workspace. Record aggregates only.

Use directly observed grades only. Leave V blank if unverified. A clear or partial view requires an observed S. If the only S is filled from another date or its origin is unknown, retain the roster and stop this comparison until the original reading is available. Do not relabel a readable image as lost. Keep unknown quality and non-recordable ERGs separate in the source record. This format cannot distinguish them. Do not substitute zero or label an unverified trace good.

## 1 · Agree before reviewing outcomes

Report and exact sentence or comparison at stake ______________________________

**Decision** ☐ Report the structural finding separately ☐ Recheck selected archived images ☐ Other __________

Decision owner __________ Analyst __________ Image reviewer / adjudicator if applicable __________

Date and version __________ Outcomes already seen __________ Any later changes and reasons __________

| Fix in advance | Local choice |
|---|---|
| One experiment or cohort, source version, eligible mice and eyes, exclusions | __________ |
| Full original visit schedule with units and allowed timing deviations | __________ |
| Primary consecutive visits A → B and next scheduled C, if any | __________ |
| Vitreous grade V and structural grade S, separate 0–4 scales, higher worse. Record modality, rubric and any shared features. | __________ |
| Minimum changes, each 1–4 points. Justify using prior grading or repeatability evidence. | V(A) − V(B) ≥ ___, S(B) − S(A) ≥ ___, because __________ |
| Retinal field, landmarks, orientation, coverage and visibility criteria at each visit | __________ |
| Original ERG recordability flag, numeric zero convention and technical verdict | __________ |
| Reference comparison in the same window and visibility group. By default, all pairs not meeting the V fall threshold. | __________ |
| Smallest result that changes the report, minimum coverage and tolerable unresolved cases | __________ |

**Optional electroretinography (ERG)** ☐ Omit ☐ Include. Same-eye amplitude magnitude, units, waveform, adaptation, stimulus and quality rule __________. Minimum fall from A ___% (1–100) justified by __________. Require two comparable good recordings and positive amplitude at A. Track missing visits, technical rejections, unknown quality, non-recordable responses and measured zero baselines separately. For the full-schedule tool, leave absent amplitudes blank and use quality `missing`. For the separate two-visit report in `window/`, omit each absent recording from `erg.csv` and keep its eye in `roster.csv`. Use the extended two-visit header when the source distinguishes non-recordable responses. Keep the numeric amplitude blank for them. The structural comparison still stands.

## 2 · Check the records

- [ ] Reconcile the original roster against one row per mouse, side and scheduled visit. Verify L/R and dates from source keys. Retain both eyes under the same mouse code. Never bridge an absent visit or split a bilateral total.
- [ ] Verify comparable retinal fields from the source images or coverage records. For a whole-eye grade, verify full rubric-defined coverage. A clear crop alone is insufficient. Record unmatched fields separately. The aggregate checker cannot verify registration or identify lesions.
- [ ] Record structural visibility independently of V. In the full-schedule tool, clear and partial views require S. Ungradable views have blank S. In the two-visit report, retain the original scores and flag disagreements with the field review. Lost views cannot have reread grades. Keep V only if independently readable. Missing imaging has both grades blank. Keep loss-of-view code 5 separately and never enter it as 0 or 4.

Stop if linkage, denominator, fields, visibility or scale cannot be verified. Reason __________

## 3 · Record the prespecified window

Use the full schedule in the local checker. Under **Compare one scheduled pair**, select A → B and first choose Clear → clear, then Partial → clear. Verify those counts against the original table. Never subtract distinct-mouse totals to form a subgroup.

Eligible mice ___ Eyes ___ Scheduled pairs ___ Missing imaging ___ Ungradable ___ V blank among readable pairs ___ Unmatched fields ___ Complete comparable pairs ___

Count each pair under its first applicable loss. Reasons __________

| Comparable A → B pairs | Eligible eye pairs | Pairs with S rise | Distinct mice eligible / with rise |
|---|---:|---:|---:|
| Clear → clear, V fall meets threshold | ___ | ___ | ___ / ___ |
| Clear → clear, V fall below threshold, including ties and increases | ___ | ___ | ___ / ___ |
| Partial → clear, qualifying V fall | ___ | ___ | ___ / ___ |

Other visibility transitions __________. For a threshold above one, optionally check smaller falls separately in the local records. The main comparison groups these with ties and increases. Report fractions only for positive denominators. Count each mouse once per category. Keep both eyes and all visits together in mouse-level checks. Analyse experiments separately.

Among clear pairs meeting both thresholds, no C scheduled ___, C missing / ungradable / partial ___ / ___ / ___, C clear ___, of which S(C) − S(A) still meets threshold ___. For the same A → B subset, optional ERG fall ___ of ___ assessable, unknown ___.

## 4 · Decide and stop

Optional masked review of existing images, selection rule and findings on the same feature __________. Could improved visibility, grading uncertainty, missing records or one mouse change the interpretation? __________

One verified exception can overturn an absolute stability claim. For a cohort claim, apply the agreed criterion to the original comparison. Sparse or absent exceptions do not establish equivalence. A higher grade alone cannot date injury or establish functional loss.

☐ Revise wording ☐ Retain wording and stop ☐ Inconclusive, state limitation and stop

Final sentence and reason ____________________________________ Date __________
