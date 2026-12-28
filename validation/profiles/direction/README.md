# Can an amplitude profile recover a known change in flash strength?

**The answer depends on the wave.** In the first rabbit recording block, the a-wave supports the known nominal increase and excludes the reverse in all nine eligible eyes at fixed gain and 10% error. One eye has a negative a-wave peak. With the same six strengths the b-wave fails an internal ordering check in nine of ten eyes. This retrospective control uses the [previously studied rabbit recordings](../../../repeat/Audit.md) within each block. It supplies no independent across-visit measurement of retinal illumination.

## The known contrast

In one eye and one block, split scotopic recordings into X at 0.01, 0.1 and 1 and Y at 0.03, 0.3 and 3 cd·s/m². These sets are disjoint. Y has exactly three times the nominal strength of X at each index. The pooled order is X₁, Y₁, X₂, Y₂, X₃, Y₃. Test the [rising response model](../Method.md) with fixed response scale, allowing up to 10% relative deviation per reading.

Compare q = 3 with q = 1/3, reversing each pair’s input order. On this grid each represents the whole corresponding open interval between 1 and the next crossing at 10 or 0.1. If both fit at fixed gain, q = 1 fits too. Directional compatibility cannot identify a threefold magnitude. The labels establish nominal flash strength only.

Each row covers ten eye recordings from five rabbits. Parentheses give distinct coded animals per cell. The two eyes of a rabbit can occupy different cells. Blocks reuse the same five codes, with [uncertain linkage across blocks](../../../repeat/Audit.md). Block 3 is a sensitivity analysis outside the source loader’s first two retained blocks.

| Wave | Block | Excluded | Internal order fails | Nominal only | Either | Reverse only | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|
| a | 1 | 1 (1) | 0 | 9 (5) | 0 | 0 | 0 |
| a | 2 | 0 | 0 | 10 (5) | 0 | 0 | 0 |
| a | 3 | 0 | 0 | 10 (5) | 0 | 0 | 0 |
| b | 1 | 0 | 9 (5) | 1 (1) | 0 | 0 | 0 |
| b | 2 | 0 | 10 (5) | 0 | 0 | 0 | 0 |
| b | 3 | 0 | 9 (5) | 0 | 0 | 0 | 1 (1) |

The [source paper](https://pubmed.ncbi.nlm.nih.gov/28303363/) reports a rising a-wave and a b-wave peak at 0.01 followed by a dip around 0.1–0.3. The contrast therefore challenges a known model assumption. The eligible a-wave outcomes persist at zero error. Freeing the response scale permits the reverse as well in eight full a-wave profiles per block.

## Dropping the weakest pair changes the answer

This post hoc check uses only 0.1 versus 0.3 and 1 versus 3. All profiles now pass the internal order check. The joint test allows separate curves but requires the same q in both waves, with gain fixed at one.

| Wave | Block | Nominal only | Either | Reverse only | Neither |
|---|---:|---:|---:|---:|---:|
| b | 1 | 5 (3) | 1 (1) | 4 (2) | 0 |
| b | 2 | 7 (4) | 1 (1) | 1 (1) | 1 (1) |
| b | 3 | 2 (1) | 3 (2) | 1 (1) | 4 (3) |
| Joint | 1 | 6 (3) | 0 | 0 | 4 (2) |
| Joint | 2 | 8 (4) | 0 | 0 | 2 (1) |
| Joint | 3 | 5 (3) | 0 | 0 | 5 (3) |

Requiring both waves turns the four reverse-only calls in block 1 into **no common fit**. For example, the rank-1 left b-wave at 0.1 and 0.3 falls from 93.59 to 69.47 µV. The minimum deviation to reconcile that pair with a rising curve is 24.12/163.06, about 14.79%. The reversed order fits the shortened b-wave profile even at zero error. Check the model and trace quality before interpreting direction. With a separate free gain per wave, all ten shortened profiles in each block admit both directions. These findings concern recorded peaks and do not establish a change in eye transmission.

## What could constrain the direction between visits?

A [mouse study, Figures 6 and 8](https://doi.org/10.1080/02713683.2022.2044055) reports pupil-area-predicted versus measured shifts in log half-saturation of 0.57 versus 0.51 and 0.80 versus 0.35. These group contrasts support checking optical records, with no validated per-eye transmission rule. A targeted search did not verify same-eye optical transmission and ERG pairs across visits in the available ocular inflammation cohorts. Without a defensible bound on delivered input from existing optical and recording records, retain both directions. A grade, pupil size or nominal flash setting alone cannot establish the sign.

## Reproduction and credit

Run `python -B -S validation/profiles/direction/direction.py`. [Counts](counts.csv) include every two-pair omission and the full three pairs, with numbered indices in increasing order. Exclude nonpositive peaks first, then test the two internal orders, then cross-set compatibility. For joint fits, “shared” allows one common gain and “free” permits different gains. Expanding q to all positive values changes no individual wave’s shortened direction verdict at 10% and adds one reverse fit in the full block-3 b-wave.

[Michael Bach, Figshare v1](https://figshare.com/articles/dataset/Test-retest_reliability_of_scotopic_full-field_electroretinograms_in_rabbits/4246982), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The source plotting script `v-log-i.R`, lines 9–30, identifies a as `PeakN1Ampl` and b as `PeakP1Ampl`. The [new projection](n1.csv) retains six N1 levels for each block, uses the same coded rank, side and block key as [P1](../../../repeat/pairs.csv), preserves sign and expresses µV in hundredths. Add `--source PATH` with the original [workbook](https://ndownloader.figshare.com/files/6925979) to check the digest and both projections. No raw traces or trace-level acceptance flags were verified.
