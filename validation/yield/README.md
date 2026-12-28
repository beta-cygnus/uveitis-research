# Can selected OCT pairs settle an archive-wide question?

**Keep the 52 screened-out pairs on the roster.** Even unanimous findings on all 43 evaluated pairs cannot establish which way a majority of 95 would go. The 12 unsuccessful registrations alone cannot close that gap.

## What is observed

The [Bristol thesis, chapter 3](https://research-information.bris.ac.uk/ws/portalfiles/portal/441134116/Final_Copy_2024_10_01_Tian_X_PhD.pdf#page=70) describes 43 of 95 pairs selected. The [2022 author manuscript, §3](https://arxiv.org/pdf/2203.00069v1#page=6) reports 31 successes among 43. **If these are the same 43**, 31/95 (32.6%) is documented yield through both stages and 31/43 (72.1%) is success among evaluated pairs. If a common success criterion could be applied to all 95, the other 52 outcomes are unknown. With 12 observed failures the possible total is 31–83. A strict majority would require 17 further successes, or 36 further failures to rule it out.

## What a separate field assessment could resolve

These examples are hypothetical. Registration status supplies **zero** independent lesion or visibility grades. First establish a [pair key](../pairs/README.md), retain all three strata and define a binary question for every pair, such as whether a specified region is demonstrably comparable at both visits. Record unresolved status separately.

* **Majority.** Even 31 confirmed yes outcomes need 17 more. If all 12 unsuccessful registrations also receive yes on independent field review, five yes outcomes must still come from the initial 52.
* **Rare discrepancy.** Fewer than 10% is an illustrative threshold. It requires 86 confirmed negatives. With 31 verified negatives, 55 more are needed, including at least 43 of the initial 52. Ten verified positives rule it out.
* **Direction.** For one signed comparison per pair (positive, tied or negative), let d be positive minus negative counts and U unresolved. The total lies in [d − U, d + U]. Strict positivity requires d > U. Each extra positive closes two units of the shortfall, a tie one, and a negative none. Even 31 positives with 64 unresolved allow a reversal down to −33.

At equal cost each resolved binary comparison narrows the range by 1/95. Check first whether enough of the excluded pairs could be resolved at all. Stop an archive-wide claim if the required count exceeds the available resolvable pairs. If the endpoint exists only in comparable fields, report that narrower denominator and field coverage separately. Do not label invisible structure negative.

These are sharp counts given only the supplied margins. Known shared visits could impose further restrictions. Pairs may share mice or scans. No independence, sampling probability, transport to other archives or eye-level prevalence is assumed.

## Replay

Run the [offline checker](coverage_bound.py) with no flags to test the examples and exhaustively check small cases. For local counts use the second or third command. The default roster is 95. Override it with `--total N`. The binary target is a **count**, defaulting to a strict majority.

```text
python -B validation/yield/coverage_bound.py
python -B validation/yield/coverage_bound.py --binary 0 31 --target 10
python -B validation/yield/coverage_bound.py --signed 31 0 0
```
