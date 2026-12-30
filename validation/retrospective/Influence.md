# How much can an unidentified mouse matter?

**One mouse total cannot erase the observed ordering in this check. Removing one from each group can.** The second result is an existence proof for possible assignments of unlabeled dots. Shayan et al. report no actual exclusions. We have no evidence that the particular pairs below are the real ones.

## One omitted bilateral contribution

Compute [the direct dark minus light contrast](Adaptation.md) after setting aside the two dots for one possible mouse in only one group. Keep all five mouse contributions in the other. Enumerate the 45 choices of two eyes among ten in each affected panel. Without an eye key, any dark pair can occur together with any light pair. The rest can always be partitioned into four bilateral slots. Allow four pixels per mark and endpoint tick, either dark-marker reading, and ignore extra restrictions from printed means and SEMs. This expands the possibilities, so a positive lower bound also holds under those restrictions.

| Week | All mice | Reg group loses one | Vit group loses one |
|---|---:|---:|---:|
| 8 | ≥51.91 | ≥16.30 | ≥5.96 |
| 10 | ≥61.91 | ≥24.57 | ≥13.58 |
| 12 | ≥38.51 | ≥1.60 | ≥13.53 |

All figures are µV rounded down. The second dark reading affects only week 12 here. [The separate calculation](directcheck/README.md) starts from the first reading and checks its constructed examples against both.

The [analysis with printed means](directcheck/Anchored.md) raises the week-12 lower bound after one Reg omission from +1.60 to +12.40 µV. For one Vit omission it rises to +24.78 µV. Both results still allow any marker pairing on the page. Week 10 has no corresponding printed means.

## One omitted bilateral contribution in each group

For weeks 8 and 12, the independent checker found explicit examples compatible with the marker locations, axes, printed dark means and original five-mouse SEMs within **two pixels**. Contrast before and after hypothetical omission in the very same example, in µV.

| Week | Full | Four mice per group | Reading tolerance |
|---|---:|---:|---:|
| 8 | +79.554 | −2.894 | 2 px |
| 10 | +86.589 | −0.725 | 3 px |
| 12 | +59.386 | −3.190 | 2 px |

At week 10, two pixels do not suffice under the SEM assumption. The [earlier bound and assignments](directcheck/README.md) and [sharper calculation](directcheck/Sharp.md) show why. Requiring five-mouse standard errors leaves at least +1.516 µV at two pixels. In this chart model a [different pair of markers becomes feasible at about 2.203 pixels](directcheck/Radius.md), allowing a reversal. This is a boundary of an assumed error model on the original image. The chart tolerances are choices for sensitivity analysis. They have no empirical error probabilities. This check measures dependence on missing pairing information and inclusion, without estimating a probability of reversal. Even a known pairing cannot resolve [cage confounding](Assignment.md).

Run `python -B -S influence.py` here and `python -B -S directcheck/omit.py` for the independent construction. [Comparison plan](Plan.md) · [Original figure](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp)
