# What if two columns of zeros are missing recordings?

**Resolve the meaning of zero before adjusting for recording gain.** In one independent control table, the apparent change in b-wave response at 1 cd·s/m² can switch from a slight fall to an increase under *every* possible choice of two missing baseline columns.

[Vats et al. 2025](https://doi.org/10.1038/s42003-025-08242-1) report ERGs at baseline and eight weeks in aged F344 rats using a Diagnosys Celeris. [Supplementary Data 21](https://pmc-oa-opendata.s3.amazonaws.com/PMC12106806.1/42003_2025_8242_MOESM23_ESM.xlsx) gives two arrangements of the control endpoint. The first has **14 populated columns**, compared with 16 at baseline. The second contains those same 14 entries plus **two all-zero columns** at all seven dark a, seven dark b and five light b levels. The paper’s Figure 1 caption reports N = 8. The worksheet does not identify which columns belong to a particular animal, eye or repeat. We cannot tell whether the zeros denote missing records, placeholders or measured responses. No assumptions about the authors’ actual analysis are necessary.

## What changes if two baseline slots were lost?

Suppose 14 baseline records were retained, each contributing equally to the 14 follow-up records. Enumerate every choice of two absent baseline slots. The remaining group mean does not depend on how the 14 retained slots are ordered. Alternatively include all 16 entries at both times, keeping the zeros.

| Dark-adapted response, µV | Start, 16 | End, 14 | End, 16 with zeros | Change with zeros | Change over all 120 retained subsets |
|---|---:|---:|---:|---:|---:|
| b at 1 | 216.81 | 245.33 | 214.66 | **−2.15** | **+11.22 to +65.26** |
| b at 10 | 186.74 | 208.31 | 182.27 | −4.48 | +8.93 to +43.31 |
| b at 30 | 185.74 | 180.22 | 157.69 | −28.05 | −18.62 to +15.55 |
| b−a at 30 | 119.23 | 126.23 | 110.45 | −8.78 | −1.69 to +25.39 |

Strengths in cd·s/m². These are descriptive column means. At 30, comparing the 14 end entries to all 16 starts gives +7.00 µV for b−a, but even the direction is unresolved when comparing with the 14 potentially retained starts. At 1, the **between-group b contrast** remains positive across retained control sets at +22.62 to +76.66 µV, assuming 16 equal slots throughout in the other group. With zeros it is +90.03. A change in the direction of one group’s summary need not reverse a difference of changes.

## Can gain alone reconcile the date blocks?

Treat every pair of slots as a possible cross-date link and use 14 different starts. Each proposed pair can have its own multiplier between 1/1.10 and 1.10. One multiplier must serve the selected strengths within the pair. Allow the tested quantity at each date to deviate by at most E µV from that model. The counts are **minimum numbers of follow-up slots out of 14 that still cannot fit**, allowing every choice of links.

| Quantity at selected strengths | E = 5 | E = 15 | E = 30 | E first allowing all 14, µV |
|---|---:|---:|---:|---:|
| b at 30 | 3 | 3 | 0 | 29.61 |
| b at 1, 10, 30 | 12 | 8 | 2 | 52.86 |
| b−a at 30 | 7 | 5 | 2 | 33.49 |
| b−a at 1, 10, 30 | 13 | 8 | 5 | **57.11** |

The first row needs no alignment of a with b or of different strengths. All multi-level rows require consistent positions across strengths within each date. For b−a also require corresponding a and b slots within each date. Only with a common accepted trace, positive a magnitude and shared trough does this subtraction represent peak relative to signal baseline. It then removes arbitrary trough movement within each trace. The [source and matching proof](Methods.md) give explicit limits and failure cases.

**The test does not measure technical error.** Aged controls can change biologically over eight weeks. Date-specific roster, reference, trial selection, waveform and recording changes could all contribute. These simulations bound the *mismatch left by a specified model on the spreadsheet*. They provide no gain or trough tolerance for Shayan’s mouse experiment and cannot validate a uveitis endpoint.

## What this means for an archive review

[Figure S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12106806.1/42003_2025_8242_MOESM1_ESM.pdf#page=1) is compatible with the zero-inclusive control means at all seven dark strengths under the chart reading allowance. The b plot in [Figure 1f](https://pmc-oa-opendata.s3.amazonaws.com/PMC12106806.1/PMC12106806.1.pdf#page=3) cannot be reconciled this way. For example, at 30 the plotted control means are approximately 158 and 214 µV respectively. Neither simply removing the two zeros nor one common scale plus a shared trough shift aligns all the main displayed levels with the table. A different averaging unit or set of accepted observations could matter. See the [coordinate checks](Methods.md).

For each record, keep separate fields for a numerical zero, an absent file, an unrecordable trace and a rejected measurement. Verify the animal and eye denominator, original mark convention and averaging weights for each display. If those are unresolved, report the alternative summaries. Avoid estimating instrument variation from their discrepancy.

[Original scope](Plan.md) · [Additional stress](Extension.md) · [Reproduction](Methods.md) · [Evidence decisions](README.md)
