# Can one recording gain and a moving trough fit your archive?

Use **positive absolute amplitudes** from the same accepted traces, with known eye-specific baseline values. The tool compares each later visit separately to visit 0. It asks whether the measurements can be reconciled under the limits you supply. A fit cannot identify a recording artifact. Failure can reflect mismatched steps, references, trace selection, waveform shape, input or a poor model.

**Stop** if you have only change scores, mismatched eyes, uncertain polarity, unreviewed traces or no common acquisition and measurement convention. Keep exclusions and the denominator separately. For a review decision, justify the limits independently of these outcomes. Otherwise label every run a hypothetical sensitivity check.

The [offline browser calculator](../../../../Calibration.html) includes the same pair and joint checks for one to three follow-ups. For two or three follow-ups on the command line, also run the [shared baseline test](Joint.md). It checks whether the same starting values work across all dates. [Fictional counterexamples](Guardrails.md) show how rounding or swapped step labels can change a result.

## Run offline

Python 3.10+ with the adjacent [calculation](../observed/README.md) included. From this directory run

```text
python -B -S local.py fictional.csv --offset-uv 5 --error-pct 0
python -B -S test_local.py
```

**Fictional example.** The [fixture](fictional.csv) has two eyes, each measured again twice at two strengths. Its four comparisons fall one apiece into the four rows below. A 5 µV shift fits at equality. The largest finite minimum is 7 µV. These choices are examples only.

## Use an authorized local copy

Start with the [blank header](blank.csv). One file covers one matched recording context. Include the same visits and strengths for every eye. Supply one row per eye, visit and strength in any order. No names or dates.

| Column | Required entry |
|---|---|
| animal | Local code starting with an uppercase letter, then uppercase letters, digits, underscore or hyphen, ≤24 characters total. Reserve `DEMO_` for fictional data only. |
| eye | L or R. One or both eyes per animal. |
| visit | Baseline 0 and at least one later code 1–9999. |
| step | Matched strength code 1–9999, up to 16 distinct codes. |
| a_uv, b_uv | Positive µV magnitudes, respectively voltage reference minus a trough, then b peak minus that same trough. Confirm common trace sets and averaging weights. |
| accepted | Exactly `yes` after source linkage and quality review. |

Plain ASCII, unquoted, case sensitive, LF or CRLF, ≤200,000 bytes and ≤2,048 data rows. No spaces, leading zeroes on integers, missing fields or duplicate keys. Use up to six digits before and six after a decimal point for magnitudes and limits. The program cannot detect an omitted whole eye, visit or step, or a consistently wrong key.

## Interpret the results

Both limits are required. For each strength i the fitted magnitudes satisfy A₁ = g A₀ + uᵢ and B₁ = g B₀ + uᵢ. One unrestricted positive g applies to all strengths of this eye and visit. Offsets may differ by strength. There is no horizontal shift or gain cap C. The offset limit bounds |uᵢ| in later µV.

`--error-pct` accepts 0–50. Zero treats printed values as exact, **including no rounding allowance**. At fraction e, each reported value m at either visit permits fitted values from m/(1+e) through m/(1−e). Nonzero allowances let the same baseline take different fitted values across comparisons, so simultaneous agreement across dates remains untested. With one strength and exact values, unchanged nonzero sign of B−A already permits some gain and shift.

| JSON result | Interpretation |
|---|---|
| gain_only | Minimum possible maximum shift is zero. |
| shift_within | Minimum is positive and within the supplied limit. |
| shift_exceeds | A fit requires a larger shift. |
| incompatible | No gain fits even with unbounded shifts. |

`--json` prints aggregate counts and exact rational strings. Only comparison counts add across rows. Eye and animal counts may overlap. `max_finite_min_uv` excludes incompatible comparisons and is null when all are incompatible. Keep small counts and linkage keys local. The tool prints no codes, writes no data and has no network access. Invalid files exit with status 2.

The test reads existing [minipig summaries](../observed/README.md) in memory to verify arithmetic. Its temporary acceptance flags do not establish actual quality. Only the fictional example ships as an input file here.
