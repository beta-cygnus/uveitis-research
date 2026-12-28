# What the two waves rule out

**One light shift fails on the plotted means. Different shifts for different units can fit both waves, including the error bars.** This is an exploratory check on the PBS panels of [Ahmed et al., Figure 7A](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0227524#pone-0227524-g007). It does not recover individual observations, establish measured light loss or explain what happened in those mice. The result makes one specific record important for a lab review. Keep both dark-adapted waves from the same eye together with the stimulus and quality information.

[Source inventory](../../../ledger/Harvard.md) · [Chart and percentage checks](Reading.md) · [Heterogeneous examples](Heterogeneity.md) · [Response model](../../profiles/Method.md) · [Pre-analysis plan](../PLAN.md)

## What can be checked

* The [Harvard deposit](https://doi.org/10.7910/DVN/IZE4OA) has [12 registered component names](../../../ledger/harvard.csv). Seven concern ERG. No named item identifies the Figure 6 eye grading. The [summary metadata](https://api.datacite.org/dois/10.7910/dvn/ize4oa/aple6f) say Figure 7 and do not show column headers. On 28 December 2026 the [service notice](https://support.dataverse.harvard.edu/status) anticipated a gradual return in the week of 4 January 2027. No file rows were verified.
* [Figure 6 and the text](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0227524#pone-0227524-g006) and the [author response](https://pmc-oa-opendata.s3.amazonaws.com/PMC7043762.1/pone.0227524.s002.docx) describe three reviewers masked to treatment, five mice per treatment and interval, and averaging by mouse. The reported day-14 clinical result refers to eight. The [reporting checklist](https://pmc-oa-opendata.s3.amazonaws.com/PMC7043762.1/pone.0227524.s001.pdf) supplies no eye key. The composite score does not separate the required domains. An eye used for day-14 terminal tissue cannot contribute a later ERG.
* The Figure 7 caption specifies a shared cohort of eight and SD bars. The graph and caption label week 3, while the preceding sentence says week 4. Use “later” until the dated recordings are available. Whether the unit was an eye, a bilateral value or a subset matters.
* The three dark-adapted b-wave group means fall by about **26%, 38% and 45%**. None reaches the lower end of the paper’s 50–60% description. Even allowing a three-pixel displacement of plotted rows and averaging individual percent falls, the [conditional upper limits](Reading.md) are 35.7%, 45.8% and 48.9%. Check the authors’ actual denominator and waveform definition before using a percentage from a summary.

## A test without fitting a curve

Use only −20, −10 and 0 dB. The fourth pair uses a different adaptation. Treat adjacent dark steps as tenfold in linear input. Use positive amplitude magnitudes. Give each unit its own nondecreasing response for each wave, unchanged between visits. Set the [vertical scale](../../profiles/Method.md) to one. Let q multiply effective input on the later visit. It applies to both waves and all three strengths for a given unit. The argument assumes the same units and weights at every comparison.

If q is common to all units, the group responses preserve their order. Compare the later middle input with the earlier dim input. Each row uses pixel heights above its own zero. No amplitude comparison crosses wave scales.

| Wave | Earlier at −20 dB | Later at −10 dB | Necessary for the means with no error |
|---|---:|---:|---|
| a | 97.5 | 109.5 | Later is larger, so q > 0.1 |
| b | 193 | 155 | Later is smaller, so q < 0.1 |

These inequalities conflict. Even if the exact linear step needs correction, a common step ratio for both waves gives the same contradiction at its reciprocal.

**How fragile is it?** Let every amplitude have relative error up to e with respect to its true value. If two observations H > L must reverse order or tie, then H/(1+e) ≤ L/(1−e). Hence e ≥ (H−L)/(H+L). This still holds for equal-weight means with the same unit-level error bound. Allowing ±3 pixels separately for each bar and the shared zero tests digitization as an additional uncertainty.

| Assumption | Necessary e at bar centers | Necessary e allowing ±3 px |
|---|---:|---:|
| q ≤ 0.1 for every unit, from a | 12/207 ≈ 5.80% | 6/213 ≈ 2.82% |
| q ≥ 0.1 for every unit, from b | 38/348 ≈ 10.92% | 32/354 ≈ 9.04% |

For a **single** q and the means alone, the first row gives the exact minimum in each column. At q = 0.05 all six values per wave fit a nondecreasing curve within that allowance. With the pixel allowance, move the a-wave zero down three pixels, the first earlier bar up three, and all its other bars down three. This example uses a twentyfold input loss. It is a feasibility witness and carries no calibration. If q is at least one, the nominal means alone need at least 30/103 ≈ 29.13% error, from the middle a-wave pair. Dimming and clearing are different hypotheses.

## What changes with heterogeneous shifts

Assume eight matched units and sample SDs as in the [constructed examples](Heterogeneity.md). For a unit with q ≥ 0.1, its earlier dim b-wave cannot exceed its later middle b-wave after accounting for error. If X and Y are the respective recorded amplitudes, every instance of (1−e)X > (1+e)Y therefore requires q < 0.1 under this model. Apply the [moment inequality](Reading.md) across those two strengths.

| Per-reading allowance | At least this many of eight require q < 0.1 at nominal rows | At least this many allowing ±3 px |
|---|---:|---:|
| 0% | 3 | 2 |
| 5% | 1 | 1 |
| 10% | 1 | 0 |

A zero lower bound is inconclusive. The last two rows use only one cross-strength constraint. They do not claim joint attainability. Exact matching to chart centers is a strong assumption. No SD or mean identifies a particular eye and the hypothetical shifts are unmeasured. Allowing retinal sensitivity, technical gain, missing strengths or a different response branch can change the conclusion.

Run `python -B -S validation/leads/harvard/constraints.py` for the [exact checks](constraints.py). Use the separate [image reader](reading.py) only with the original published TIFF and Pillow. Every number above is a sensitivity calculation on the published bars. **Q1–Q3 stay open.** First check the file headers for animal, side, date, wave, linear strength and accepted recording. Seek the matching *nonterminal* grading key and coverage only if the units and timing can be reconciled.
