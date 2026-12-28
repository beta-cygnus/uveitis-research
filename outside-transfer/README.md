# What carries over from the six-mouse scenario?

In the [Paris control records](../outside/README.md), choosing the right index eye raises the chance of meeting the dark-adapted rule. **The larger difference here is in the light-adapted records.** These conditional percentages belong to the Paris sample. The [JAX calculation](../control/Design.md) gives eligible recording dates equal weight. Paris dates are unavailable, so neither the size nor the between-condition ordering of the difference can be attributed to a facility.

## Same mice, different index assignments

Sample six distinct mice uniformly from the 60 current controls in [Liber et al.](https://doi.org/10.1186/s12916-026-04873-1). A hit means an index-eye b-wave at least 20% lower than its fellow at the common +0.3 log setting. The group rule requires at least three hits. Balanced means three right and three left assignments selected without seeing the responses. A change means the same six pass for exactly one fixed side.

| Response | All right | Balanced | All left | Right minus left | Change |
|---|---:|---:|---:|---:|---:|
| Dark | 2.663% | 0.961% | 0.058% | +2.605 points | 2.722% |
| Light | 8.794% | 3.537% | 0.539% | +8.255 points | 9.324% |

Eight dark pairs meet the right criterion and three the left. Light counts are 12 and five. The central 95% sample count ranges for dark are 0–3, 0–2 and 0–1 in table order. These discrete quantiles describe six-mouse draws from known records. They do not estimate how another population would behave.

## How sensitive is this?

* Select one of the four current panels uniformly first, then six distinct mice within it. The dark gap falls to 0.893 points. Only one panel has three qualifying right eyes. The light gap is 8.104 points. Adding the six previously published controls to the uniform mouse sample instead makes the dark gap zero.
* All 60 current pairs are complete for both responses. As a post hoc stress, omit the same mice from both. The light-minus-dark difference in gaps starts at +5.650 points. It stays positive after any three omissions. Four can reverse it. With six omitted it spans −2.832 to +11.253 points. These are attainable extrema, without missingness probabilities or claims about animals outside the archive.
* At a 30% dark shortfall only two right and one left pair qualify. Neither fixed side can give three hits. A balanced assignment can, with probability 0.0088%. Balancing need not put the result between the two fixed-side values.

The rule is illustrative. These probabilities cannot establish disease frequency, false-positive rates or an optical effect. Keep the observed side, condition and selection rule when comparing records.

A [matched selection analysis](matched/README.md) checks whether the result is explained by the sampling rule, missing pairs or extreme values.

## Verification

[Scenarios](scenarios.csv) cover all three cutoffs and group sizes. [Sensitivity](sensitivity.csv) reports extrema within each condition. Probabilities are fractions of one, differences in percentage points. [Code](transfer.py) enumerates selected counts from right-only, left-only and neither by multiplying binomial coefficients, then enumerates balanced assignments within each sample. A separate calculation tracks attainable paired counts after omissions. [Tests](test_transfer.py) invert factorial moments and exhaust small cases.

Run `python -B -S transfer.py` and `python -B -S test_transfer.py` with Python 3.10+. Both default to the sibling `outside/` directory and accept `--outside PATH`. The two CSVs summarize [the Liber, Barboni, Aoki, Kremers and Vaillend archive](https://doi.org/10.12751/g-node.91g71z) via [derived right/left ratios](../outside/ratios.csv). They are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
