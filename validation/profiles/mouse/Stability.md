# Did different eyes drive the split contrast?

**No.** This post hoc check of the four current [Liber et al. control panels](Source.md) found exactly the same eligible eyes in both splits at each error allowance. However, changing the tolerance changes the set of eyes. We repeated the [planned check](PLAN.md) on the 108 eyes eligible everywhere, representing 55 mice. The older Mdx52 panel stays separate and is excluded throughout.

Before digital scaling, 12 of 120 eyes failed nominal order at zero error. Eleven decreased between positions 3 and 4, one between 2 and 3. Both comparisons include those positions. The same Mdx2cv eye remained incompatible at 5% and 10%. Its minimum allowance is approximately 10.50014%. No eye failed at 20%.

## Fixed eligibility

A hit means the peaks rule out gain one after multiplying both Y amplitudes by 0.75, allowing either input direction. Each cell is a count of eyes.

| Per-peak tolerance | Eligible at this tolerance | Lower hits | Upper hits | Lower hits in fixed 108 | Upper hits in fixed 108 |
|---|---:|---:|---:|---:|---:|
| 0% | 108 | 105 | 50 | 105 | 50 |
| 5% | 119 | 99 | 7 | 89 | 7 |
| 10% | 119 | 45 | 0 | 35 | 0 |
| 20% | 120 | 1 | 0 | 0 | 0 |

At 10%, the brighter-peak rule flags 27 of 119 lower-split eyes, or 17 of the fixed 108. In both sets the profile adds the same 18 eyes across 17 mice and misses no peak flag. Counting mice with any hit, the profile increases the total from 20 to 31 in the larger set and from 14 to 25 in the fixed set. Restricting analysis to complete bilateral records gives 44 vs 26 eye hits among 118 eyes, and 35 vs 17 among 106 eyes respectively. At 20%, the brighter-peak count remains 17 on the fixed set while profile detection falls to zero. A [matched single-pair cutoff](Threshold.md) accounts for the full difference at the four planned error settings. The methods answer different questions and this ordering depends on the tolerance.

## Omission checks at 10%

Differences in percentage points among remaining eligible eyes. Dropping one mouse removes all its eyes together. These ranges are descriptive, without independence assumptions or sampling intervals.

| Base | Removed in turn | Lower minus upper profile | Lower profile minus its brighter-peak check |
|---|---|---:|---:|
| 119 eyes | Each of 4 panels | 34.09–40.23 | 13.64–18.39 |
| 119 eyes | Each of 60 mice | 36.75–38.46 | 13.68–15.38 |
| 108 eyes | Each of 4 panels | 28.40–35.44 | 14.81–20.25 |
| 108 eyes | Each of 55 mice | 31.13–33.02 | 15.09–16.98 |

**A narrower result depends on one panel.** Restricting the input shift to the nominal direction adds four upper-split hits at 10%, all in two Mdx2cv mice. Three eyes from both mice remain in the fixed set. Removing that panel leaves no such hits.

The splits modify **different peaks** at positions 2 and 4 versus 3 and 5. These are overlapping, differently altered profiles of the same records. Their contrast cannot identify a preferred recording range or estimate disease sensitivity. It supports checking an archive on its actual strength grid and error allowance.

## Independent replay

Run `python -B -S validation/profiles/mouse/stability.py`. The [checker](stability.py) uses the [derived profiles](profiles.csv) and compares its counts against [detection.csv](detection.csv). For each strength ordering, a positive pair u before v requires e ≥ (u−v)/(u+v). Take the maximum over all ordered pairs and zero. This suffices by selecting the running maximum of each amplitude's lower allowed true value. Only the two interleavings X₁,Y₁,X₂,Y₂ and Y₁,X₁,Y₂,X₂ are possible away from equality. A tie must satisfy both orders and cannot rescue a failure of both. All comparisons use exact fractions.

Derived summaries credit [Liber, Barboni, Aoki, Kremers and Vaillend](https://doi.org/10.12751/g-node.91g71z), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
