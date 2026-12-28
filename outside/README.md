# Does the dark–light difference transfer outside JAX?

**Only the dark-adapted majority carries over.** In four wild-type control panels from [Liber et al. 2026](https://doi.org/10.1186/s12916-026-04873-1), the right-eye b-wave was smaller in 33/60 mice in the dark and 37/60 in the light. The difference is **−6.7 percentage points**. The JAX result motivating this check had more right-lower measurements in the dark than in the light. Our [two-part criterion](PLAN.md) required both a dark majority and that relative direction.

| In the same 60 mice | Light right lower | Light left lower |
|---|---:|---:|
| Dark right lower | 27 | 6 |
| Dark left lower | 10 | 17 |

No ties. The median right/left amplitude ratio was 0.984 dark and 0.924 light. The median of the within-mouse dark ratio divided by the light ratio was 1.028, with 25/60 below one. Only 16 mice changed direction. As a post hoc sensitivity, swapping both side labels consistently in three of the ten light-only mice would meet both criteria. Two swaps can only close the four-count gap. This does not imply labeling errors.

## Scope and stress checks

* The publication describes a Paris-Saclay/CNRS-led study under French oversight. Its binocular RetiPort records used automatic artifact rejection. The [JAX screen](https://doi.org/10.1371/journal.pgen.1011886.s002) used another system with a reported side sequence. Some breeding stock originated at JAX. These are separate recording programs. Eye-level order, quality logs and exact dates are unavailable here.
* We used the common labelled strength +0.3 log cd·s/m² in the two Liber conditions. It is an internal comparison. Adaptation and equipment differ, and the settings across studies are unmatched. Across five dark strengths 29–33 of 60 were right-lower, always fewer than the same 37 light observations. Each mouse counts once at each strength.
* One panel alone met both criteria. After omitting each panel in turn the direction contrast ranged from −15.9 to −2.3 points. The separate Mdx52 data were reused by Liber from a previous paper. All six control mice were right-higher in both conditions. Adding them gives 33/66 versus 37/66. No printed control number occurs in two workbooks.
* Sex, litter, instrument, sample size and recording context limit generalization. A small direction change cannot identify the cause of either result. The practical implication is to retain side and condition and check local reference records before interpreting an imbalance. Neither study validates a uveitis marker.

## Offline replay

Use Python 3.10+ with its standard library. Run `python -B outside.py` and `python -B test_outside.py` for 15 summaries and sensitivity tests. To verify the 396 ratios, add `--archive PATH_TO_ORIGINAL_ZIP` to the first command with the [deposited archive](https://doi.gin.g-node.org/10.12751/g-node.91g71z/). The script checks the pinned SHA-256, reads the wild-type b-wave columns on sheets 1 and 3, verifies eye text against both mouse-label fills, and joins on printed mouse number and side. The older dark sheet interleaves eyes. All included values were positive. No complete five-point dark profiles or light amplitudes repeated across the 132 eyes.

`ratios.csv` contains only panel labels and six right/left ratios per control mouse. `results.csv` holds derived summaries. Both are adaptations of [Liber, Barboni, Aoki, Kremers and Vaillend's dataset](https://doi.org/10.12751/g-node.91g71z), distributed here under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Original identifiers and wave amplitudes are omitted.
