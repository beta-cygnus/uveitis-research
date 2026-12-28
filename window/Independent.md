# Independent arithmetic check of the fictional example

Run `python -B window/independent.py` from the project root. This offline check reads only the invented files in `fictional/`. It builds a separate in-memory SQLite calculation, then compares every field with the command-line report at five sets of thresholds. It also checks three deliberately altered recording rows in SQL. An explicit non-recordable response stays separate from the technical verdict. It does not validate real records, study independence or biological interpretation.

## Denominators

The roster has 16 eyes in 8 mice. Of 32 eye-visit slots, 31 have source rows, 31 have field records and 29 have recordings. Nine eyes from six mice have a stable four-component total. Eight have a structural rise. Six stable pairs from four animals have matched clear fields. Five of those six show a rise. Four retain the rise after both masked readings on comparable clear fields, and three also have a vitreous drop. Only one of these three has a qualified recording pair. That pair meets the 20% criterion. Omitting structure from the sum changes which totals are stable. Four eyes are then stable, two have source structural rises and neither is corroborated.

| Recorded vitreous comparison | Corroborated rise | Ruled out | Unresolved | Total eyes |
|---|---:|---:|---:|---:|
| Fell | 4 | 2 | 3 | 9 |
| Other measured pair | 1 | 2 | 3 | 6 |
| Missing pair, outside contrast | 0 | 0 | 1 | 1 |

The checker enumerates all 64 assignments of the six unresolved **report statuses** among eyes with two recorded vitreous grades. It uses exact fractions and repeats every assignment after dropping both eyes of each mouse. The difference, fall minus other, runs from 4/9 − 4/6 = **−2/9** to 7/9 − 1/6 = **11/18**. Each of the eight separate omissions still allows both signs. The overall deletion envelope is **−17/40 to 3/4**. This is a sensitivity check on an incomplete report. It assigns no missing grades and gives no probabilities to the completions.

## Failure checks

SQL nulls retain uncertainty while a negative completed component defeats a conjunction. Nine malformed inputs test a duplicated roster eye, unmatched case or padding in animal codes, reused acquisitions, mixed studies, a graded lost view and vitreous code 5. Changes are made in memory only. Replacing the four source loss codes with blanks changes only the loss tally. A complete negative masked reading prevents unanimity even if the second reading is missing. Moving the single qualifying amplitude just above the exact cutoff changes the combined count without affecting the structural contrast. A threshold with no qualifying vitreous falls yields an undefined difference.
