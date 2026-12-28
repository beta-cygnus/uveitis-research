# Did extra strengths explain 45 detections versus 27?

**The threshold explains the entire primary difference.** In the [planned comparison](PLAN.md) at 10% error, a single brighter pair with a matched cutoff flags exactly the same 45 of 119 eligible eyes as the full fixed-scale test. The prespecified drop of at least 20% flags 27 of them. The additional 18 eyes belong to 17 mice. Eleven of those mice had no other flagged eye under the 20% rule.

This is a **post hoc** comparator prompted by the observed difference. It uses the same eligible eyes and the same digital multiplication of Y by 0.75. Eligibility still uses the full unmodified split. A single pair alone cannot establish the optical direction, check other strengths or certify eligibility.

## Matching the cutoff

Write the peaks in increasing nominal strength order as A, B, C, D. After the change they are A, 0.75B, C, 0.75D. With relative error up to e on each reading, the lowest compatible value for C is C/(1+e). The highest for the next reading is 0.75D/(1−e). Incompatibility requires

**0.75D/C < (1−e)/(1+e)**.

Equality passes. At 10% this requires a drop **strictly greater than 2/11**, about 18.18%. Among initially compatible eyes, the only comparisons that can newly fail in the nominal direction are A to 0.75B, C to 0.75D and A to 0.75D. The last never contributes on this grid.

## Sensitivity

Each entry counts **eyes / distinct mice** with at least one such eye, including mice with one eligible eye. These are four current [control panels](Source.md), 120 eyes of 60 mice. The two splits overlap. The dim and bright columns can overlap too. The last two columns count rejections of unit scale under the indicated direction assumptions.

| Split | Error | Eligible | ≥20% bright | Matched bright | Matched dim | Nominal direction | Either direction allowed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lower | 0% | 108/55 | 17/14 | 105/55 | 0/0 | 105/55 | 105/55 |
| Lower | 5% | 119/60 | 27/20 | 99/57 | 0/0 | 99/57 | 99/57 |
| Lower | 10% | 119/60 | 27/20 | 45/31 | 0/0 | 45/31 | 45/31 |
| Lower | 20% | 120/60 | 28/20 | 1/1 | 0/0 | 1/1 | 1/1 |
| Upper | 0% | 108/55 | 0/0 | 27/19 | 49/32 | 63/40 | 50/33 |
| Upper | 5% | 119/60 | 0/0 | 9/6 | 17/12 | 25/17 | 7/5 |
| Upper | 10% | 119/60 | 0/0 | 0/0 | 4/2 | 4/2 | 0/0 |
| Upper | 20% | 120/60 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |

For the lower split the matched bright and full rejection sets agree eye by eye at all four errors. Under the nominal direction this extends to every error because neither comparison starting at A has a drop. When reversal is allowed there are two exceptions between the tested values. One eye admits reversal while failing the bright test over approximately [5.704%, 9.838%) and another over [15.501%, 16.036%). The lower endpoint is the larger of the errors needed for initial eligibility and for reverse order. The upper endpoint is the error needed for the bright pair.

In the upper split at 10%, the dimmer pair accounts for all four nominal flags. Reversal makes all four compatible. At 5%, seven eyes in five mice still fail in both directions, all through a dim-pair conflict with the nominal order. **Match the error budget before crediting extra strengths**, then report the binding pair and whether changing the assumed direction changes the decision. These examples concern a digital perturbation of one strength series per eye. They do not quantify detection of disease or technical failure.

Run `python -B -S validation/profiles/mouse/threshold.py` for an independent exact-fraction replay. The [script](threshold.py) checks both splits against the published tables and prints only aggregate results. Adapted from the [Liber et al. archive](https://doi.gin.g-node.org/10.12751/g-node.91g71z/) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
