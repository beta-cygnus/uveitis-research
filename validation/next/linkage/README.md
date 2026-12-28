# How much does losing the eye key change the decision?

**The same total can select entirely different eyes.** To test linkage itself we started with published repeated measurements in three separate settings, hid their labels and computed what alternatives the remaining information would allow. These are deliberate errors in a simulation. All primary analyses retain the original keys. None of these controls supplies an EAU eye key.

## Repeated recordings from one eye per animal

The [Tang scatter experiment](Tang.md) uses 24 separable paired rat b-wave readings. At the plotted centers, the original pairs show six declines of at least 20%. A sorted match gives zero. A different permutation gives six, but in none of the same first-session records. This survives the coordinate checks described there. There are 25 observations in the study. The 25th scatter pair remains unresolved. The [repeat simulation](../repeat/README.md) uses the complete series of 25 within-eye change markers for its primary analysis.

## Keeping the whole flash series together

We kept each of the [12 minipig right eyes](../pig/README.md) intact within each session and hid only the animal identifier across sessions. “Folder retained” means permutations must respect the three original source folders. “All” relaxes that restriction and ignores dates. Ignore tissue labels for this test. In the four-step subset we first retain the fixed eleven verified report pairs and then hide the keys. This favors the anonymous procedure because it gives it the correct subset in advance.

| Printed dark b-wave comparison | With original keys | Folder retained | All assignments |
|---|---:|---:|---:|
| Six steps, any decline ≥20% | 7/12 | 6–8 | 4–9 |
| Six steps, both a rise and a fall ≥20% | 4/12 | 3–6 | 2–8 |
| Four stronger steps, both directions at any magnitude | 5/11 | 0–7 | 0–9 |
| Four stronger steps, any decline ≥20% | 3/11 | 2–3 | 1–4 |

Of 3,456 possible whole-profile assignments within folders for the eleven retained pairs, 546 reproduce the five-eye count of mixed signs. Matching that count alone cannot validate an animal link. These are possibilities under the restrictions, not probabilities of real errors. The six-step analysis includes technically questionable values retained for comparison. The [marker review](../pig/audit/README.md) defines the four-step subset. [All 20 count checks](hidden.csv)

## Retaining animal identity while losing side

[Sourd et al.](https://doi.org/10.1016/j.omta.2026.201726) provide baseline and week-10 thickness and ERG measurements for two primates, both eyes. On the [reported values](../../../adjacent/eyes.csv), thickness and light-adapted b move in opposite directions in **both left eyes**. Keep ERG labels intact and exchange the complete right and left thickness trajectories within each animal. The count stays two, now **both right eyes**. The b-wave example also holds across each labeled amplitude repeat and ±2 µm per thickness reading. Swapping only the ERG records while keeping thickness labels would not have the same effect. One flicker repeat can tie at 118 µV, so [the permutation table](sourd.csv) uses the reported summaries. The [source guide](../../../adjacent/SOURCE.md) explains why a thickness change cannot serve as a tissue injury grade.

## Archive check

Check raw headers against an independent source roster for both animal and side, and document each date and retained acquisition. Then count mismatched records, complete pairs and animals. Matching totals or distributions alone is insufficient. For Shayan, no permutation of the [anonymous markers](../selection/README.md) has been adopted as a recovered label.

Run `python -B -S relink.py`, `python -B -S tang.py` and `python -B -S check.py`. The first program fixes the order of early records and tracks the set of already assigned later records together with the running count of qualifying eyes. It accounts for all 12! unrestricted assignments without saving each permutation, checks all folder-restricted alternatives by enumeration and exhausts 512 small event matrices. The [independent check](check.py) uses inclusion–exclusion to verify all 20 whole-profile counts. The [single-rabbit example](Rabbit.md) tests a related error, replacing an absolute measurement with a fellow-eye ratio.
