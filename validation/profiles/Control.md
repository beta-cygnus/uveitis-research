# A proposed prediction lost to the simpler comparison in all nine eligible eyes

**Do not use the reciprocal predictor to fill a missing ERG peak.** In the [planned comparison](https://github.com/beta-cygnus/uveitis-research/blob/11c82235c3624dcc8deea7ee66d0346923f3eb62/validation/leads/PLAN.md), the median absolute percentage error was **22.29%** for the reciprocal curve and **15.63%** for a simple ratio baseline. The baseline also missed some observations substantially. Neither is an accepted substitute for an actual trace.

## What was held out

We used [the deposited rabbit peaks](https://doi.org/10.6084/m9.figshare.4246982.v1) through the [existing numerical projection](../../repeat/pairs.csv), the authors’ loader key and the first two eligible recording blocks. For each eye we withheld the later 1 cd·s/m² b-wave amplitude from both predictors. The early readings at 0.1, 1 and 10 and the later readings at 0.1 and 10 were the only predictors. The data had been examined for a different question before this plan. These are within-profile checks of a known control, with no prospective cohort claim.

* [Reciprocal prediction](../../evidence/Identification.md) interpolates the inverse later amplitude linearly between the two inverse earlier endpoint amplitudes, evaluated at the inverse earlier middle amplitude. Invert the result to predict the later middle peak.
* The benchmark multiplies the earlier middle amplitude by the geometric mean of the two later/earlier endpoint ratios. Absolute percentage error divides by the observed held-out amplitude.
* One left eye had unordered early peaks (202.39, 187.90, 259.88 µV). The remaining nine eyes in five animals met the entry rules. Both methods use exactly these eyes. The geometric baseline had lower error in **9/9**. The result survived deleting each animal with all its eyes. [Held-out readings](held.csv) · [Animal omissions](omissions.csv)

| Link and visits | Eligible | Median error, reciprocal | Median error, baseline | Reciprocal wins |
|---|---:|---:|---:|---:|
| Study ID, blocks 1–2 | 9/10 | 22.29% | 15.63% | 0/9 |
| Name numeral, blocks 1–2 | 9/10 | 22.29% | 18.60% | 1/9 |
| Exclude conflicting IDs, blocks 1–2 | 6/6 | 25.18% | 22.90% | 0/6 |
| Study ID, blocks 2–3 | 10/10 | 11.11% | 10.86% | 3/10 |
| Name numeral, blocks 2–3 | 10/10 | 15.72% | 17.69% | 4/10 |
| Exclude conflicting IDs, blocks 2–3 | 6/6 | 9.75% | 12.61% | 2/6 |

None of the six primary-strength analyses met the rule of both a lower median and more wins than losses. Of nine contiguous three-level windows with the primary IDs and visits, one did (0.0003, 0.001 and 0.003). Its medians differed by only 0.04 percentage points. Two windows had no eligible eyes. [All comparisons and exclusions](predictions.csv) use overlapping observations. There are five animals, with conflicts in the session spacing and identity conventions documented in the [independent workbook audit](../../repeat/Audit.md). No recording-quality flags were available.

## Does a more flexible response rescue the interpretation?

[The ordered-profile analysis](Method.md) uses the whole matched profile, with no hidden peak. The tests below use five strengths (0.1, 0.3, 1, 3, 10) and allow a common light input factor q between 0.5 and 2. Results are numbers of eyes out of ten, partitioned by the **first** failed requirement. Each error budget is allowed on each individual reading.

| Maximum error | Ordering already fails in a visit | Passes ordering but no common scale works | Works only with changed scale | Fixed scale possible |
|---|---:|---:|---:|---:|
| 0% | 7 | 3 | 0 | 0 |
| 5% | 7 | 0 | 2 | 1 |
| 10% | 6 | 0 | 1 | 3 |
| 20% | 2 | 3 | 1 | 4 |

At 10%, **six of the seven** eyes incompatible with the fixed-scale explanation already violate the within-visit order. Only one passes the order check and requires a scale other than one. Three of ten remain compatible with horizontal shifts alone. If q is restricted to [1, 2] or held at 1, the fixed-scale count is zero. These tolerances are hypothetical. The 20% budget admits additional eyes past the first check, which is why some later failure counts increase.

All eleven strengths fail the ordering check in every eye even at 20%. This is consistent with the [reported rabbit peak and dip](https://pubmed.ncbi.nlm.nih.gov/28303363/). Reporting only a poor fit would risk interpreting the known shape as a new retinal finding. Also, adjacent tested inputs differ by at least a factor of three. The [independent calculation](Checks.md) shows that any arbitrarily small allowed shift in either direction gives the same set of orders here as the full 0.5–2 range. Without additional shape information this test cannot estimate the magnitude of optical change.

[All light ranges and linkage sensitivities](shapes.csv) · [Per-eye minimum tolerances](minimum.csv). Run `python -B -S validation/profiles/control.py` from the project root to regenerate the five tables in memory and compare every output. This control cannot establish a fact about uveitis, injury, actual light delivery or recording acceptability.
