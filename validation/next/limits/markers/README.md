# How much can a stored ERG mark matter?

**Check the voltage reference and both marks before interpreting gain.** In one public example, moving the trough to the local minimum raised both amplitudes by 0.28–3.53 µV. Moving only the positive peak one sample later on the identical waveform instead produced a fitted offset of **+7.52 to +9.16 µV**, although the trough never moved. This second test is a deliberate displacement. Neither calculation measures reader disagreement.

## What is observed

[Lindner 2025](https://doi.org/10.1007/s10633-025-10017-2), [supplement 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12137496.1/10633_2025_10017_MOESM1_ESM.zip), supplies one example exam. The paper describes a C57Bl/6J mouse dataset. The object's species and strain fields are blank. It records adult wild type and disease “None”. It has both eyes, repeated trials and one stored a and B time per ERG channel. B explicitly references a. The package example describes the marks as imported. Marker provenance does not establish human review or replicate annotations.

Use the arithmetic mean of all stored trial columns at each dark-adapted strength. No additional filter or trial rejection. This transparent comparison does not reconstruct the original software's displayed average. Define N as the mean pre-flash voltage, T the a-marker voltage, P the B-marker voltage, A = N − T, B = P − T and D = B − A = P − N. A lower T increases both positive distances. It cannot change D while P and N are fixed.

| DA label and side | Trials | Stored a / B, ms | Move a to local minimum, µV | Move a one sample later, µV | Move B alone one sample later, change in D, µV |
|---|---:|---:|---:|---:|---:|
| 1 R | 4 | 13 / 35.5 | +3.53 | −6.34 | −14.91 |
| 1 L | 4 | 13.5 / 35.5 | +0.86 | −2.23 | −13.64 |
| 3 R | 3 | 9.5 / 34.5 | +1.74 | −7.24 | −10.49 |
| 3 L | 3 | 10 / 34.5 | +0.28 | −4.47 | −12.63 |

[Planned timing check](PLAN.md) · [Marker summaries](markers.csv) · [One timing change across strengths](shared.csv). At every search radius from the tested 0.5, 1, 2 and 4 ms, the deepest point in these four means was one sample (0.5 ms) **earlier**. Dropping each trial in turn gave improvements of 0.13–3.94 µV. A common shift could reflect time indexing, processing or mark selection. It does not establish an error in the archive. For the separate dim DA 0.01 pair, the ±2 ms search already admits a nonpositive A in both eyes. Arbitrary nearby samples need not be credible troughs.

**Post hoc peak check.** On the same trace the [two-amplitude model](../../calibration/PLAN.md) enforces g = D′/D and u = A′ − gA. Moving only B one sample later gives g = 0.95358–0.96935. Since A is unchanged, the inferred u equals A(1−g). Moving both marks one sample earlier as a timing convention check gives g = 0.99287–1.00529. [Exact calculation before rounding](peak.csv). There was no physical gain change between the two evaluations of a trace.

## Can trial splits bound gain?

The [secondary check](Split-plan.md) uses every balanced complementary partition, two versus two at 1 and one versus two at 3. Each level has three partitions and two orientations. With stored times fixed, the largest reciprocal D factors were **1.048 and 1.145** at 1 (R, L), **1.046 and 1.099** at 3. The largest fitted |u| was 41.07 µV, or 41.80 µV using the earlier a mark in both halves. These residuals include differences in waveform shape and noise. They cannot serve as bounds on pure marker movement or electronic gain.

No cross-strength split correspondence is known. Across all 36 formal combinations per eye (18 reversal pairs), no two D ratios x and y matched exactly. The smallest symmetric proportional change to the two destination D values allowing a common ratio is |x−y|/(x+y), from first contact of their relative intervals. It ranged from 0.063% to 4.60% on R and 0.023% to 11.42% on L. Keeping offsets free and allowing each split mean's B time independently within ±0.5 ms by linear interpolation, the gain intervals intersected in **36/36 R and 26/36 L** combinations. A unit gain was possible in 12 and 0 respectively. These are overlapping scenarios within one exam. No frequency or statistical inference follows.

## Decision for Shayan

[The original analysis](../../shayan/README.md) uses another study at 24.1 cd·s/m². Its waveform processing, comparable sweep membership and acquisition stability are unverified. Inspect retained raw records, averaging weights, both marker times and the voltage reference together if available. Use D to remove shared trough movement only. For trough voltage errors ε₀ and ε₁ relative to a fixed rule, the net additive error at gain g is gε₀ − ε₁. Even known per-visit limits δ give a net bound gδ₀ + δ₁ under unchanged baseline and peak definitions. A single-trace difference does not set that bound.

[Feola et al.](https://doi.org/10.1167/tvst.12.11.14) found a dark a-amplitude consistency ICC of 0.99 for trained manual versus automated readings in eight rats followed across four weeks. Preprocessing and selection differed. This is neither repeated human marking nor a µV limit on trough displacement. No matched reader series was identified in the focused search. Keep gain and shift limits hypothetical absent independent local evidence.

## Reproduce

Run `python -B -S markers.py` with Python 3.10+ for offline consistency, signs and split combinations. Add `--source PATH` for the downloaded supplement ZIP or its [identical ERG.rda](https://github.com/moritzlindner/ERGtools2/blob/cdb8946dafe8fc09bd17a291709165461c9d5e85/data/ERG.rda). This verifies all four derived tables. Only the hash-pinned binary vectors are read. No R code runs.

The file is `S1_ERGtools2_0.8.5/ERGtools2/data/ERG.rda` (SHA-256 `b165d13843bf313af29b3a8c83466b4ef846a5c2a24b4e25e42f56c07f4dfd29`). Data are 699-row trial matrices in nV. Times are in ms, marker times in seconds, with no index adjustment. ERG records 1, 2 are DA 0.01, 5, 6 are 1 and 9, 10 are 3. Right precedes left. OP channels are excluded. [Splits](splits.csv) use lexicographic two-trial subsets containing trial 1, or each singleton, against the remaining columns. Reverse the orientation by replacing g with 1/g and u with −u/g. Divide the extrema of positive D intervals oppositely for the B timing check.

Derived summaries calculated here from Moritz Lindner's supplementary example. [Article licence](https://creativecommons.org/licenses/by/4.0/). ERGtools2 0.8.5 declares GPL v3 or later. No package code or raw recordings are included.
