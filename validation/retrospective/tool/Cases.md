# Fictional checks for the paired-eye calculator

[cases.json](cases.json) contains four complete CSV examples and 20 malformed ones. No source records are included. Expected values were calculated by hand and separately verified with exact fractions.

- Each `changes` and `BA` array lists changes in trough depth, b, and estimated peak in that order. Depth is −a and peak is b + a. Signed a may equal zero. A negative peak stays negative. Fractions are strings. Null means that a mean or contrast is unavailable.
- Each subset counts units and animals with at least one included eye. Average eyes within animal, then average animals equally within group. Subtract group A from B. A unit containing several animals still counts once in the unit tally. Flag a group represented by only one unit even if it contains several animals.
- `all` uses eyes with all four amplitudes. `joined` further requires 1 at both scan dates. `omitted` is the remainder of the complete ERGs. `incomplete` counts rows absent from all three subsets. An unknown scan is not a measured failure of image quality.
- `sharedAnimals` and `sharedUnits` count overlap between joined and omitted eyes after grouping. A single animal can contribute one eye to each subset. Distinct animals can still share assignment units.

In the first example, including all complete ERGs gives a B−A peak change of −5/3, while requiring eligible scans gives +3. A weighted combination of the two subset means need not reproduce the full mean because bilateral animals can contribute with different weights. Validate the nesting, duplicate keys and nonblank values before filtering incomplete rows.
