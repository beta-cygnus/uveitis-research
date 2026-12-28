# The right count can select the wrong records

**Six flags, no overlap.** In each of two rat scatter plots, six baseline records have a measured decline of at least 20% at the digitized centers. A different pairing of exactly the same first and second session values also flags six, yet **none of the original six baseline records** is flagged. A lab checking an archive transfer could reconcile its dashboard totals and still open an entirely different set of recordings for review.

This is a post hoc counterexample using [Tang et al., Figure 2b and 2c](https://doi.org/10.1007/s10633-025-10045-y). Each plotted point supplies two measurements from the same left eye one week apart. The point is a local pairing, with no animal identifier recoverable across panels. The two endpoints use the same cohort of 25 normally sighted rats and must not be pooled. No assignments between waves, clinical labels or estimates of real linkage errors are involved.

## What happens when the session link is suppressed?

A flag means the second magnitude is at most 0.80 times the first, inclusive. Both axes are positive magnitudes in µV. Values outside parentheses use the scatter centers. Parentheses allow each coordinate to vary within the [published project boxes](../tang/pairs.csv) of ±3, 4 or 5 source pixels as described in the [source audit](../tang/README.md). Same rank joins smallest with smallest. Reverse rank joins smallest with largest. Unrestricted bounds allow every permutation.

| Scatter and resolved eyes | Plotted pairs | Same rank | Reverse rank | Unrestricted |
|---|---:|---:|---:|---:|
| DA10 b, 24 | 6 (4–6) | 0 (0) | 9 (9–10) | 0–15 (0–16) |
| PhNR-B, 25 | 6 (6–7) | 1 (0–5) | 12 (11–13) | 1–21 (0–21) |

The same-rank shortcut understates the linked counts across all allowed coordinates in both panels. The reverse ordering is not generally the largest possible count. The suppressed-key bounds deliberately discard other information including the separate distribution of paired changes. For full-cohort counts, use the [rank plots](../tang/README.md). Their 25 dark b-wave markers give five center flags instead of six in the 24-point scatter. Retaining the paired scatter is necessary here to ask which baseline positions change status.

**One unresolved dark b-wave pair.** Suppose exactly one further pair of positive magnitudes is missing and all 24 resolved marks are distinct. Adding even an arbitrarily large first measurement and arbitrarily small second measurement raises the same-rank count to at most three. This is the most favorable case for flags at every sorted position. If the extra pair does not flag, the sorted count stays zero. One can then pair the 24 original marks by same rank and leave the new pair together, giving a zero-flag assignment. Sorting cannot spoil this property. If the extra pair flags, the original linked count is at least five of 25. Either way, the same-rank count falls short by at least two. This conditional result does not identify the missing point.

## Exact checks for the stated boxes

Run `python -B -S tang.py` in this folder. The script keeps panels separate and checks the following.

* For a fixed permutation, raising any baseline or lowering any later value cannot remove a flag. Sorted order statistics also move monotonically. Simultaneous opposite corners therefore give sharp extrema for these independent boxes, including when ranks change. The boxes do not capture hidden points, a mistaken axis interpretation or shared calibration restrictions.
* For the largest unrestricted count, visit baseline values from smallest to largest. Match the smallest remaining later value if it flags, otherwise skip that baseline. Larger later values cannot help a skipped baseline. An exchange with a later, less constrained baseline preserves any achievable maximum. Reverse both sorts and use the strict complement to maximize nonflags. Subtract from the sample size to obtain the minimum. Small cases are checked against all permutations.
* For the six-flag counterexample, choose six large baseline records that cannot flag with their own plotted partners anywhere in the boxes. Give these the six smallest later upper endpoints in increasing order of baseline lower endpoint. Pair remaining baseline upper endpoints and later lower endpoints in increasing order. Direct inequalities verify that the first six always flag and the rest never do. This is a single fixed reassignment per wave, with no saved or inferred identities. Its count agrees at the centers. Its flagged baseline positions stay disjoint from the original flags throughout the boxes.

For a transfer audit, verify the eye, session and waveform keys and compare the flags on the same baseline records before relying on an aggregate count. The 20% threshold is illustrative.

Source and changes — Xiuying Tang, Carla J. Abbott, Penelope J. Allen and Chi D. Luu (2025), [Inter-session repeatability of electroretinography and visual evoked potentials of the Celeris system](https://link.springer.com/article/10.1007/s10633-025-10045-y), Figure 2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These are new arithmetic comparisons of digitized coordinates.
