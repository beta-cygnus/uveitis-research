# Independent check of the two-visit peak threshold

Run `python -B -S oracle.py` and `node compare.cjs` here. The [Python check](oracle.py) enumerates the endpoints of each gain interval. The [JavaScript comparison](compare.cjs) runs the [calculator](../threshold.js) on the same tables, then reverses the row order and swaps the arm labels separately. The 34 synthetic tables provide 136 exact reference values and 272 symmetry checks. These check arithmetic on fictional data. They supply no independent measurements.

## Derivation

Write P = b−a, retaining either sign. An eye in V has weight +1 divided by the number of animals in V and the number of eyes from its own animal. R uses the negative of its corresponding weight. The baseline reciprocal gain is 1. Each follow-up reciprocal gain h lies in [1/G,G]. It can be shared by all records, by group, by animal, or assigned to each eye.

For fixed h, write N = Σw(hP₁−P₀) and B = Σ|w|(1+h). A signed error of at most E on the peak at each recording can change the contrast by at most EB. The bound is attainable. Subtract sign(w)N/B from each final P before multiplying by h and subtract its opposite from the initial P. The resulting contrast is exactly zero. The required error for those gains is |N|/B.

If the numerator has opposite signs at two corners, interpolate the gains to solve N = 0. A zero at a corner also suffices. Otherwise the numerator has fixed sign on the box. Every point is a mixture of corners, and the ratio there is an average of the corner ratios with weights proportional to the mixture weights times B. Since B is positive, one of the corners attains the minimum. Enumeration is exponential, so this reference check is restricted to small examples.

## Reading the examples

* At G = 1, B = 4. Peak contrasts of 12 and 16 µV require 3 and 4 µV per date respectively.
* In `numerator-alone-fails`, one common h gives |N| = 13+h and B = 2+2h. The smallest numerator occurs at 1/2, but the smallest ratio occurs at 2 and equals 5/2 µV.
* In `four-distinct-levels`, the four thresholds are 113/27, 1963/486, 1801/495 and 3467/1017 µV as sharing is relaxed from all records to individual eyes.
* In `equal-peak-unequal-trough`, E is zero. The calculator's balanced trough example requires 12.5 µV per date and makes an adjusted magnitude nonpositive. A peak threshold alone cannot guarantee acceptable amplitudes or a fit within a given trough allowance.

[cases.json](cases.json) stores the profile columns in order as group, animal, eye, a0, b0, a1, b1. Inputs are decimal strings and expected values are exact integer or fraction strings. Use `python -B -S oracle.py --write` to regenerate the file. The oracle minimizes only peak error for a single comparison. It does not estimate recording accuracy, choose a unique gain assignment or test a common assignment across multiple follow-ups.
