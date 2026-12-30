# Which changes survive the choice of displayed repeat?

**Four eyes in two animals.** For the four conditions below, all 16 b-wave amplitudes move up in NHP1 and down in NHP2, even taking the least favorable pair of displayed repeats in each eye. In NHP2 both DA10 peak estimates nevertheless rise, while both LA3 peak estimates fall. A b-wave amplitude alone can give a different impression from the estimated peak relative to baseline.

## Independent readback

[Sourd et al. (2026)](https://doi.org/10.1016/j.omta.2026.201726), [supplementary document 1, figures S3 and S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/mmc1.pdf#page=7), PDF pages 7 and 9, captions on 8 and 10. © 2026 The Author(s), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transcribed the numbers, changed the layout and computed the comparisons below.

Read baseline on the left half and week 10 on the right half of each sheet. Within each half, **right eye comes first**. The underlined headers separate times in ms from amplitudes in µV. The numbered rows are repeats. The unnumbered line below the rule is the instrument summary, preserved as printed. The 98 rows for DA0.01, DA3, DA10 and LA3 were read twice before comparison. All 340 populated measurement cells agreed including signs and decimal places. The extra 48 OP and flicker rows also agreed on visual recheck, including ten flicker lines already seen when checking file format.

- NHP1 left DA0.01 has **three** numbered rows at each date despite the captions describing duplicates. All three are included. DA0.01 has no displayed a-wave.
- The instrument labels a as negative. Where both waves are present, define the estimated peak `P = b + signed a` if b is measured from that same trough. Each a and b pair comes from one row. P is derived. It is not an independently graded waveform feature.
- NHP2 right DA10 baseline b times are 44.9 and 69.7 ms. The printed 57.3 ms summary alone suggests shortening by 11.2 ms, but the possible repeat changes span −24.4 to +2.0 ms before rounding stress. In contrast, DA3 b times increase by at least 1.8 ms across all four eyes after stress.
- The displayed flicker label is LA 30Hz, while its instrument header says 28.3 Hz. OP and flicker cells enter the transcription check only.

Run `python -B -S check.py` next to [records.csv](records.csv). Optional `--pdf PATH` verifies the supplement hash. [The script](check.py) reconstructs both layouts of the second transcription and checks the saved SHA-256 digests in memory, normalizing CSV line endings to LF. Digests check file consistency. Source interpretation still requires visual inspection.

## What changes with the reading?

Change means week 10 minus baseline. First compare the printed summaries. Then choose any one numbered repeat at each date in each panel, without tying row numbers between panels or across dates. Finally allow independent shifts of half a printed last digit on every component, ±0.5 for integers or ±0.05 for one decimal. This is a display-precision stress test. It does not estimate recording noise or enforce exact agreement with the instrument's unrounded mean. Summary and mean-of-repeat intervals overlap for every checked core field.

| Eye | DA10 b change, stressed µV | DA10 P change, stressed µV | LA3 P change, stressed µV |
|---|---:|---:|---:|
| 1R | 74 to 108 | 82 to 99 | 18.30 to 27.10 |
| 1L | 8 to 37 | 37 to 46 | 45.10 to 64.40 |
| 2R | −68 to −39 | 8 to 34 | −60.85 to −56.45 |
| 2L | −81 to −55 | 6 to 24 | −25.25 to −17.15 |

DA3 is less clear in NHP2. The stressed changes in P span −3.45 to +6.15 µV right and −8.95 to +23.45 µV left. Across all 12 paired-wave comparisons, 10 signed a changes and 10 P changes keep a strict sign. Only 9 of 16 b times do.

For each animal take the left eye's dark-minus-LA3 change minus the right eye's corresponding change, in µV. All eight ranges stay negative. This is a descriptive comparison under the stated reading allowances. Side is confounded with the eye-specific exposure, and the two animals differ. Repeats do not increase the number of animals.

| Animal | DA3 b | DA3 P | DA10 b | DA10 P |
|---|---:|---:|---:|---:|
| 1 | −125 to −25 | −82.1 to −11 | −148 to −58 | −108.1 to −54 |
| 2 | −112.5 to −27.3 | −58.8 to −4.3 | −90.5 to −20.3 | −71.7 to −15.2 |

## Can a single gain erase all the estimated peak changes?

Per eye, fix the reference gain to 1 and allow any positive inverse gain h shared across the selected week-10 panels. Let E be an extra error allowance in µV on **each P separately at each date**, before gain correction. For an individual pair of repeats, baseline P lies in [x₋, x₊] and follow-up in [y₋, y₊] after display stress. Positive endpoints permit the substitution z = h/(1+h). Equality is possible exactly when

```text
(x₋ − E)/(x₋ + y₊) ≤ z ≤ (x₊ + E)/(x₊ + y₋).
```

Every lower bound must fit under every upper bound at one z in (0, 1). [check.py](check.py) solves those linear inequalities with fractions and minimizes E over the actual numbered choices, including all 64 assignments per eye for three paired-wave panels. No interpolation between numbered repeats is needed. With just two exact panels D and L the minimum simplifies to |D₀L₁ − D₁L₀| divided by D₀ + D₁ + L₀ + L₁.

| Eye | DA3 + DA10 stressed E | DA10 + LA3 summary E | DA10 + LA3 repeats E | DA10 + LA3 stressed E |
|---|---:|---:|---:|---:|
| 1R | 0.547 | 9.473 | 7.263 | 6.547 |
| 1L | 0 | 4.633 | 1.806 | 1.044 |
| 2R | 0.680 | 21.420 | 18.778 | 18.193 |
| 2L | 0 | 8.800 | 6.443 | 5.783 |

For every eye and reading scenario, adding DA3 to DA10 + LA3 gives exactly the same minimum. The dark-only check admits zero in both left eyes under stress. The combined check does not. This result depends on sharing gain across dark and light responses, on a common trough within each a/b pair, and on the chosen error budget. Different gains by condition can always align individual positive peaks. No disease effect, safety verdict, visibility calibration or causal comparison follows from these examples.
