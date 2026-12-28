# Same-eye research tasks

**2026-12-28 UTC** · 39 of 40 project tasks complete · 1 active · 0 planned · 3 independent evidence needs.

All four available workers contributed. The diagram groups related tasks. The register gives the specific dependencies, including cross-links. A completed calculation can rule out a proposed inference. External questions are separate from the completion count.

![Four workstreams and the evidence needed to make a decision](Task-Graph.svg)

[Download the register](tasks.csv) · [Research updates](UPDATES.md) · [Project guide](README.md)

## Visibility

| ID | Status | Work | Requires | Owner |
|---|---|---|---|---|
| V1 | done | **[Bilateral source](source/README.md)** · Record uncertain readings and grading limits for six mice | — | Lead |
| V2 | done | **[Possible eye histories](model/README.md)** · Establish the forced example and exact cost by visibility threshold | V1 | Lead |
| V3 | done | **[Independent enumeration](proof/README.md)** · Check the full grid with separate state enumeration | V1 | Methods |
| V4 | done | **[Fixed miss counts](model/Simulation.md)** · Compare random placement, directed placement and correlated errors | V2 V3 | Lead |
| V5 | done | **[Structural persistence](sensitivity/README.md)** · Condition complete paths on no latent decline and report support | V4 | Methods |
| V6 | done | **[Linked grade uncertainty](intervals/README.md)** · Compute exact bounds for an archive when only partial views may hide one category | V4 T1 | Lead |
| V7 | done | **[Vitreous grade sensitivity](read/README.md)** · Test how local grading errors affect the two illustrative mice | V2 M6 | Anatomy |
| V8 | done | **[Eye correspondence](pairing/README.md)** · Test whether a single unknown left-right match changes the direction of the comparison | V2 V3 T6 H5 | Lead |

## Function

| ID | Status | Work | Requires | Owner |
|---|---|---|---|---|
| F1 | done | **[Direct data search](ledger/SEARCH.md)** · Separate indexed papers, retrievable files and verified eye keys | — | Evidence |
| F1a | done | **[File-level evidence](ledger/Harvard.md)** · Determine which registered files identify ERG or eye grades in the Harvard candidate | F1 | Lead |
| F2 | done | **[Rat endpoints](ledger/README.md)** · Check inflammation, photoreceptor loss and ERG at animal level | F1 | Evidence |
| F3 | done | **[Labelled primate eyes](adjacent/README.md)** · Compare localized findings, thickness and ratio versus amplitude | F1 | Anatomy |
| F4 | done | **[Veterinary comparisons](vet/README.md)** · Audit paired b-wave responses and missing anatomy in seven horses | F1 | Anatomy |
| F5 | done | **[Human evidence](human/README.md)** · Bound recorded anterior relapses and fibrosis in the later abnormal ERG stratum | F1 | Methods |
| F6 | done | **[Optical effect on ERG](optics/README.md)** · Quantify optical changes compatible with amplitude ratios and challenge a simple model | F4 | Methods |
| F7 | done | **[Decision and prior work](value/README.md)** · Challenge novelty and define a decision worth changing | F1 T4 | Evidence |
| F8 | done | **[Local versus global function](linked/README.md)** · Verify explicitly linked formal fields and full-field electrical follow-up in human reports | F5 | Evidence |
| F9 | done | **[Spatial response model](spatial/README.md)** · Quantify when an unchanged global measurement can hide a local change | F6 F8 | Lead |

## Anatomy

| ID | Status | Work | Requires | Owner |
|---|---|---|---|---|
| M1 | done | **[Matched mouse series](mouse/README.md)** · Retain conflicting mean and plotted positive grades as separate readings | F1 | Evidence |
| M2 | done | **[Fellow-eye pairings](errors/README.md)** · Check error bars over possible bilateral pairings | M1 | Methods |
| M3 | done | **[Thickness and ERG](thickness/README.md)** · Bound overlap without matching markers or crediting hidden dots | M1 | Lead |
| M4 | done | **[Calibration challenge](critique/README.md)** · Cross-check thickness and reproduce 360 settings with a counterexample | M2 M3 | Anatomy |
| M5 | done | **[Masked grade report](zhu/README.md)** · Verify whether changes remain informative at wider chart tolerances | M1 | Evidence |
| M6 | done | **[Two structural readouts](joint/README.md)** · Test if one visibility explanation works for both structural series | V1 V2 | Anatomy |
| M7 | done | **[Shared score components](anchors/README.md)** · Identify whether the same features enter two nominally separate measurements | F1 | Anatomy |

## Archive

| ID | Status | Work | Requires | Owner |
|---|---|---|---|---|
| T1 | done | **[Archive contract](archive/README.md)** · Reject invalid grades and report schedule, attrition and ERG quality | — | Methods |
| T2 | done | **[Browser parity](webcheck/README.md)** · Compare browser and Python aggregate counts and error handling | T1 | Methods |
| T3 | done | **[Visibility coding](clarity/README.md)** · Keep a lost view distinct from the worst score and model field coverage | T1 | Methods |
| T4 | done | **[Bristol archive fit](external/README.md)** · Check original eye identifiers in candidate records and decision value | F1 T1 | Evidence |
| T5 | done | **[Next scheduled visit](persistence/README.md)** · Check persistence without skipping unavailable follow-up | T1 | Evidence |
| T6 | done | **[Laterality check](side/README.md)** · Test whether within-mouse orientation predicts later histology beyond tied outcomes | T1 | Evidence |
| T7 | done | **[Fixed review budget](reread/README.md)** · Compare dates under a fixed review budget with all feasible ties | T6 | Evidence |
| T8 | done | **[Lost structural views](missing/README.md)** · Account for all measured vitreous falls even when the structural image is ungradable | T1 | Methods |
| T9 | done | **[Unknown V and S](denominator/README.md)** · Bound the rate of joint change when the number of eligible windows itself is unknown | T1 | Evidence |

## Integration

| ID | Status | Work | Requires | Owner |
|---|---|---|---|---|
| H1 | done | **[Offline workbench](Explore.html)** · Exercise assumptions and a fictional archive offline on desktop and mobile | M4 V4 V6 F6 T2 T5 | Lead |
| H5 | done | **[Expanded lab controls](app/README.md)** · Cross-check visit and visibility comparisons, missing views and spatial response controls | H1 T8 F9 | Lead |
| H2 | done | **[Reproduction and scaling](replay/README.md)** · Time identical work on one, two and four workers and test a held-out Amdahl prediction | V5 F5 M5 T2 | Lead |
| H3 | done | **[Lab decision brief](Brief.pdf)** · Provide a one-meeting archive proposal, alternatives and stopping criteria | V6 V7 F6 F7 M6 M7 T3 T4 T5 T6 T7 T8 T9 F8 F9 H1 H5 | Lead |
| H6 | done | **[Interactive eye match](app/README.md)** · Recalculate the matched example offline and cross-check all 84 comparison settings | V8 H5 | Lead |
| H4 | active | **[Release checks](VERIFICATION.md)** · Check the extracted package, references and public repository | H2 H3 H6 F1a | Lead |

## External

| ID | Status | Work | Requires | Owner |
|---|---|---|---|---|
| Q1 | external | **[Verified same-eye export](archive/README.md)** · One independent archive with eligible animal, eye, visit and exact endpoint keys | F1 T1 | External |
| Q2 | external | **[Visibility evidence](fields/README.md)** · Independent masked grades and comparable field coverage at each visit | T3 | External |
| Q3 | external | **[Functional endpoint](mouse/README.md)** · Quality-qualified linked amplitudes with the same measure and units over time | F2 M3 | External |
