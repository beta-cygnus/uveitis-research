# When can unchanged input explain B416?

**At a gain cap of 1.10, unchanged effective input fits only if the shared offset can reach 84151/9900 µV, just over 8.50 µV.** The offsets must differ by at least 5.06 µV across strengths. A single offset across the recording fails regardless of size. Check whether the original reference and trough marks could support that much *variation* before interpreting a fitted input change.

This post hoc check uses the [printed B416 right-eye distances](../../pig/printed.csv), dark steps 3–6. Keep the [original curves](../../pig/smooth/Exact.md) at q=1, one gain 1/G≤g≤G, and 10% allowance relative to each fitted magnitude at both visits. Add a signed offset uᵢ in later µV, [shared by a and b at each step](../observed/README.md). A constant voltage translation of the entire trace cancels in both distances. The offset represents a possible relative movement of the trough, without establishing its cause.

## Two measurements set the limits

* The last b requires u₆ ≥ **L(g)** = 215.44/1.1 − g × 153.29/0.9.
* The first retained a requires u₃ ≤ **H(g)** = 25.35/0.9 − g × 24.73/1.1.

Both L and L−H decrease with gain. At G=1.10, u₆ must reach at least 8.500101… µV. At that gain u₃ is at most 3.436666… µV. Thus u₆−u₃ ≥ 12532/2475 µV even if lower gains are allowed.

## One construction attains both limits

At nominal strengths 0.1, 0.3, 1 and 3 use the following fitted earlier magnitudes.

* A = (24.73/1.1, 41.99/1.1, 64, 83)
* B = (190, 221.87/0.9, 170.31/0.9, 153.29/0.9)

At g=1.10 choose u = (H, H, H, L). The later readings gA+u and gB+u fit all eight reported values. The underlying A rises and B peaks at 0.3. Squared adjacent magnitude ratios stay within the input ratios in either direction, so log-linear interpolation satisfies K=½ and K=1.

| Gain cap G | Smallest possible maximum absolute offset | Single offset across strengths? |
|---|---:|---|
| 1.00 | No fit | No |
| 1.10 | 8.500101… µV | No |
| 166011/146362 ≈ 1.134249 | 2.666680 µV, rounded | Yes |
| 193896/168619 ≈ 1.149906 or higher | 0 µV | Yes |

For any G, step 4 requires g≥(289.11/1.1−45.81/0.9)/(221.87/0.9−41.99/1.1)=104904/103133, because the offset cancels in B−A. Starting there, the exact minimum maximum offset is max(0,L(G)) and minimum spread is max(0,L(G)−H(G)). [The replay](fixed.py) checks both at this starting gain and the three feasible table boundaries. Keeping A and B fixed and interpolating the offsets between successive gains preserves every linear measurement constraint and both bounds. Above the last boundary keep the zero-offset fit.

Run `python -B -S fixed.py`. These are conditional model limits for one non-uveitis recording pair. Neither the gain, offsets nor actual input change was measured. [Source and linkage limitations](../../pig/Source.md). Calculations use [Czech Academy of Sciences, Institute of Animal Physiology and Genetics, 2025](https://doi.org/10.5281/zenodo.15130305), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
