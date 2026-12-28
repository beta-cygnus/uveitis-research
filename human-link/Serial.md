# Can unchanged fundus grade establish stable ERG amplitude?

**No.** In a small published Vogt–Koyanagi–Harada series, 5 of 12 eyes met an illustrative 20% fall in the scotopic b-wave between months 12 and 24 despite unchanged three-level fundus grades. At least one eye met the amplitude criterion in 3 of 6 people and both eyes did so in 2 of 6. The counts survive every plausible ordering of the two amplitudes within each person. This exploratory check uses no assumed right/left slash convention.

## Source and denominator

This check was added after the original scope note. The scotopic b-wave was selected after looking at the available tables. It is the first full-field amplitude column and is legible across visits. No significance test is intended.

Viviane Mayumi Sakata, [2015 University of São Paulo thesis](https://doi.org/10.11606/T.5.2015.tde-23092015-155728), Part I. The numbers were read in the [publicly indexed thesis copy](https://www.academia.edu/86539785/An%C3%A1lise_integrada_de_par%C3%A2metros_cl%C3%ADnicos_estruturais_e_funcionais_nas_fases_aguda_e_n%C3%A3o_aguda_da_doen%C3%A7a_de_Vogt_Koyanagi_Harada_estudo_longitudinal). The university PDF itself could not be compared. Treat the count as provisional.

* **Table 9, p. 47**, gives the da Silva fundus severity grades by eye. At month 12 the three category counts are 14, 1 and 3, agreeing with the narrative. Seven of nine participants have month-24 grades. All 14 eyes with both grades were unchanged. This coarse grading can miss local change.
* **Section 5.1.4 and Table 13** report 18 eyes at month 12 and 12 eyes at month 24 for full-field ERG. A cataract precluded the final assessment in one of the seven participants with both fundus visits. Among all 14 paired fundus grades, the number also meeting the amplitude criterion is therefore bounded by 5–7 if the two unavailable eyes could go either way.
* **Table 14, p. 58**, gives two amplitudes per person and time in microvolts. The first column is the scotopic b-wave, separate from the maximal response. Both month-12 and month-24 pairs match **Appendix 8** for all six complete participants by the study's own labels. No linkage to other studies was made.

## Check the result without choosing an eye order

For each labelled person compare the two month-24 amplitudes with the two month-12 amplitudes in both possible orders. A 20% fall means the later amplitude is at most 0.8 times its baseline. The numbers of eyes meeting that criterion under the two orders are equal in every person. Three people contribute zero eyes under either order, one contributes one, two contribute two. Repeating with ±0.5 µV bounds for rounding to the printed integers keeps all 24 candidate comparisons on their original side of the threshold. The greatest possible fall below it is under 16.64%, the smallest above it exceeds 28.18%.

Using the thesis's stricter **greater than 30%** annotation instead, three people contribute zero, one contributes either zero or one, one contributes either one or two and one contributes two under the possible orders. This gives 3–5 qualifying eyes using the printed amplitudes. The wider range is a stress test that deliberately ignores clues in the author's percentage-change columns. It does not revise their own classification. Run `python -B serial_grades.py` to check the aggregation of the two-order counts without publishing individual records.

## What could explain the difference?

The thesis describes opacity and inadequate dilation exclusions in §4.2.3, a common recording approach in §4.5 and problems with colour photography that delayed documentation. It provides no independent visibility grades and recording acceptance flags at both visits. The inflammatory worsening episodes described in Table 10 arose during months 6–12. They cannot establish a vitreous fall during months 12–24. Timing, measurement and disease effects cannot be separated.

These are selected historical records from the same São Paulo service as the other analyses. Participant overlap is possible. The finding supports retaining a qualified functional measurement alongside structural grades. It does not validate a percentage threshold, estimate functional loss, or establish that an unchanged grade reflects an unchanged retina.
