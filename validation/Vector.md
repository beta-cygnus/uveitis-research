# Can the mouse labels be checked without the two key weeks?

**Yes, for whole plotted trajectories.** Ignoring the mouse numbers and withholding weeks 7 and 8, each published total has exactly one way to add six component curves to reproduce its other ten weekly values. In all six cases those curves carry the same mouse number as the total. This verifies internal linkage across panels. A common relabelling across all seven panels, an upstream recording error or a side swap before summing the eyes would be undetectable.

The source is [Avik Shome’s 2023 Auckland thesis](https://hdl.handle.net/2292/68877), Appendix Figures 2 and 3, printed pp. 129–130 ([PDF pp. 142–143](https://researchspace.auckland.ac.nz/server/api/core/bitstreams/67884525-0490-47d2-b781-d8477899590a/content#page=142)). Printed p. 36 identifies Chapter 2 as a reproduction of the [2023 journal article](https://www.mdpi.com/2227-9059/11/7/2022). These are two renderings of the same study. Printed p. 42 describes the integer scores of 0–4 per eye and bilateral addition. Page 53 states that the highest observed structural grade was 3, reached by half of the eyes at the end.

## What the new reading resolves

| Weeks 7 to 8 | Vitreous, A3a | Fundus structure, A2d | OCT retinal layers, A3b | All six components, A3c |
|---|---:|---:|---:|---:|
| M4 | 6 → 1 | 3 → 4 | 5 → 7 | 34 → 36 |
| M6 | 3 → 2 | 2 → 2 | 3 → 5 | 26 → 29 |

M4 requires a vitreous fall in each eye and a structural rise in one eye under the stated scoring assumptions. M6 does not assign the vitreous fall and retinal-layer rise to the same side. Neither example establishes comparable views, tissue onset or retained function.

All **234** previously nominated values in these three component panels match, including week 0. The nine earlier ambiguous entries resolve as follows.

| Panel | Mouse | Weeks | Values in order |
|---|---|---|---|
| Fundus structure | M3 | 9–12 | 4, 4, 4, 5 |
| Fundus structure | M5 | 7 | 3 |
| OCT retinal layers | M3 | 7 | 6 |
| OCT retinal layers | M4 | 2, 9 | 0, 7 |
| OCT retinal layers | M6 | 2 | 2 |

**An independent arithmetic route to the same selection.** A3c totals all six components. Subtract A2a–c (disc, vessels and retinal tissue) from A3c. Compare that remainder with the sum of each earlier candidate set for A2d, A3a and A3b. This step never uses the newly measured marks in the three target panels. Exactly **1 of 128** sets fits across weeks 1–12, with earlier reading numbers **4, 1 and 10** respectively. At week 2 the remainders are 2 for M4 and 6 for M6, resolving an ambiguity that pooled summaries could not distinguish.

## Checks and discrepancies

* Each embedded chart has its own legend. The check translates each filled marker shape onto its legend symbol using all drawing operations and geometric offsets. M1 and M6 are both red but use a circle and a star. M4 is the downward triangle. The horizontal legend line supplies the origin even for the asymmetric star. Control entries M7–M10 were excluded by shape. Text extraction lists M9 before M8, which is a reason to avoid assigning identity by text order.
* The component tick spacing is 112.5 local units per point, versus 20 for the total. The largest deviations from the integer grids are 0.75 and 0.50 local units respectively. Three interior vertical cuts through each connecting segment match the line centre to the interpolated markers. All 42 trajectories match a unique line within 0.012 local units. The sums match all 78 total markers. The label test tries all 6⁶ combinations per total before checking the two excluded visits.
* Both sources describe no structural response in M6 over the first six weeks. The plotted values at weeks 5 and 6 are 1 and 2. The stated final range 40–43 for M1–M5 also misses the plotted M5 total of 44, which is corroborated by its components (8 + 8 + 8 + 5 + 7 + 8). The description of a steady rise should not be treated as a monotonicity constraint. There are 12 falls in 66 weekly total transitions. The plots cannot explain the text discrepancies.

## Replay

Run `python -B validation/probe.py PATH_TO_THESIS_PDF source` with the original PDF above, pypdf (tested with 6.21.4) and the directory containing the original project `paths.csv` and `readings.csv`. The script checks the document fingerprint, reads the PDF forms in memory and writes nothing. The check is specific to this document. The SHA-256 is `b5d3c275d29aa470f6364e8e4c0ec5ac5dc16046e7a5dfec23ae7d5992845d4d`. No figure or source document is redistributed.
