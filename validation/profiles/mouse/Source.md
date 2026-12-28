# Five-level mouse control profiles

[profiles.csv](profiles.csv) contains the dark-adapted b-wave shapes of 66 wild-type control mice, one row per eye. The source is [Liber, Barboni, Aoki, Kremers and Vaillend, *Electroretinogram Defects In Mouse Models Of Duchenne Muscular Dystrophy*](https://doi.org/10.12751/g-node.91g71z). This adaptation is distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), the license in the deposited archive. The changes are selection of wild-type dark b-waves, exact within-eye normalization, replacement of the source keys and reordering. No source IDs, unscaled peaks or light responses are included.

## Record layout

* `panel` identifies the source workbook family. The control mouse counts are DMDnull 12, Mdx 16, Mdx2cv 16, Mdx52 6 and Mdx5cv 16. Keep the previously reused Mdx52 panel identifiable as in the [original control audit](../../../outside/README.md).
* `rank` starts at one within panel. After pairing by the original control number and the labeled side, sort by the complete normalized right vector then the normalized left vector. This is a derived order, unrelated to recording time or the row order of any other file. The mouse key is **panel plus rank**.
* `side` is R then L for each pair. Both sides belong to one mouse. They are not two visits.
* `dark_-3.7`, `dark_-2.7`, `dark_-1.7`, `dark_-0.7`, `dark_0.3` follow the workbook's log strength labels in cd·s/m². Taking those labels as base 10 gives proportional linear strengths 1, 10, 100, 1000, 10000. Each cell is a positive rational string accepted by Python's `Fraction`. Divide each source peak by that eye's own peak at +0.3 using the stored decimal strings. The last value is exactly 1 by construction.

Normalization preserves within-eye ordering and ratios. It removes the overall amplitude scale. It also shares a denominator across levels. The final 1 is neither a calibration measurement nor evidence that measurement error is zero. Separate normalization of right and left does not preserve their absolute amplitude ratio. These control records provide no uveitis grades, optical transmission or repeated-visit linkage.

## Replay

From the project root run `python -B -S validation/profiles/mouse/source.py`. It verifies the LF-normalized table digest, pair roster, canonical ranks and exact positive ratios. It also compares sorted right/left shape ratios within each panel and level to the corresponding [published project ratios](../../../outside/ratios.csv), divided by each mouse's right/left ratio at +0.3. The relative tolerance of 10⁻¹⁴ accommodates the earlier file's floating-point divisions. This is a distribution check independent of row order. The last normalized level is a trivial identity.

Add `--archive PATH` for the original [G-Node ZIP](https://doi.gin.g-node.org/10.12751/g-node.91g71z/). The [verifier](source.py) uses the pinned archive digest and [workbook checks](../../../outside/extract.py) for dark sheet 1 only. It independently parses the stored decimal values, checks eye labels and colors against those keys, recomputes the full table and verifies all five distributions of the original right/left ratios per panel.

| Panel | Rows | Identifier and five peak columns |
|---|---:|---|
| DMDnull | 37–60 | P and Q–U |
| Mdx | 46–77 | P and Q–U |
| Mdx2cv | 46–77 | P and Q–U |
| Mdx52 | 27–38 | O and P–T |
| Mdx5cv | 46–77 | P and Q–U |

Both modes read local files and print checks only. A successful replay establishes consistency with the deposited tables. It cannot verify the original acquisition settings or trace quality.
