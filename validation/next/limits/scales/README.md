# How large is a trough-independent peak in an unrelated mouse archive?

**Use these as examples of scale only.** The same fractional change can represent very different voltages. In 60 wild-type mice at +0.3 log cd·s/m², the bilateral mean peak relative to baseline ranges from 117 to 556 µV. A hypothetical 10% change would span about 12–56 µV. This is arithmetic on single-session controls. It gives no rate, bound or estimate of recording drift in another dataset.

## What is measured

The [study](https://doi.org/10.1186/s12916-026-04873-1) defines dark-adapted amplitudes from baseline Z to trough T and from trough T to peak H. The three highest levels have measurable a-waves in the paper. Available selected a and b magnitudes are positive in the archived control cells. With the same trace and reference, subtracting them removes T:

`P = b − |a| = (H − T) − (Z − T) = H − Z`

We calculate this **signed** difference within eye, then average right and left. The archived amplitudes support the algebra but cannot independently verify each original waveform, trace acceptance or peak assignment. A gain affecting both amplitudes still scales P. The archive has no longitudinal uveitis measurements. Nominal levels, devices and study conditions are not interchangeable.

| DA level, log cd·s/m² | Complete mice of 60 | Median a, µV | Median b, µV | P minimum / median / maximum, µV |
|---|---:|---:|---:|---:|
| −1.7 | 56 | 36.27 | 397.94 | 146.64 / 363.68 / 647.45 |
| −0.7 | 60 | 156.26 | 436.25 | 98.44 / 286.45 / 531.85 |
| +0.3 | 60 | 321.48 | 611.42 | 117.38 / 294.33 / 555.59 |

Summaries use four current control panels and equal weight per complete mouse at each level. The median P is calculated from paired differences. Seven a-wave blanks at −1.7 affect four mice, three missing both eyes and one missing one. No absent measurement is zero. The six Mdx52 controls from earlier work form a separate, fully complete panel. These are the same animals as in the [five-level b-wave check](../../../profiles/mouse/Source.md), with a different endpoint.

## Fields and replay

[scales.csv](scales.csv) contains one row per mouse at each of three log levels. Use `panel` plus `rank` as the key. Rank follows the existing ordering by normalized right and then left b-wave vectors. `reused=1` denotes Mdx52. `n_complete_eyes` counts available a/b pairs and `missing_a` counts absent a amplitudes. Columns `a_uv`, `b_uv` and `p_uv` are blank unless both sides are complete. `b_all_uv` retains the bilateral b mean even where a is missing. Decimal digits support computational replay and do not quantify measurement precision.

Run `python -B -S scales.py` here to check the table digest, counts, signed differences and missingness. Add `--archive PATH_TO_ZIP` to rebuild in memory using the [existing workbook reader](../../../../outside/extract.py). Optional `--root` specifies the project root. The replay verifies the ZIP digest, labels, units, side legend, mouse keys and normalized b-wave vectors. It joins **by mouse and side** within workbook. It does not assume row order across waves. On dark sheet 1 use S–U in all but Mdx52, which uses R–T.

| Control panel | a rows | b rows | Mice |
|---|---|---|---:|
| DMDnull | 5–28 | 37–60 | 12 |
| Mdx, Mdx2cv, Mdx5cv | 6–37 | 46–77 | 16 each |
| Mdx52 | 6–17 | 27–38 | 6 |

**Source and license.** [Liber, Barboni, Aoki, Kremers and Vaillend, Electroretinogram defects in mouse models of Duchenne muscular dystrophy](https://doi.gin.g-node.org/10.12751/g-node.91g71z/), [DOI](https://doi.org/10.12751/g-node.91g71z). The derived CSV and data summaries are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include selecting wild-type dark-adapted records at three strengths, replacing source identifiers, matching amplitudes, flagging blanks, calculating signed differences, bilateral averages and summaries. No original workbook, eye-level amplitudes or source IDs are included.
