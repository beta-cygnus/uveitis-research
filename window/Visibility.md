# How many findings appeared when the view cleared?

The two-visit report separates **field coverage** from the **presence of original structural grades**. Choose a total and direction in the Lab report view. Every row concerns eyes from that group. Rises are recorded changes under the specified threshold. They cannot date the onset of an injury.

| Field comparison in the fictional study | Matching pairs | With both original structural grades | Recorded rises |
|---|---:|---:|---:|
| Stable four-component total, clear at both visits | 6 | 6 | 5 |
| Stable four-component total, impaired then clear | 1 | 1 | 1 |
| Stable four-component total, clear then impaired | 0 | 0 | Unknown |
| Unknown four-component direction, clear then impaired | 1 | 0 | Unknown |
| Stable three-component total excluding structure, clear twice | 4 | 4 | 2 |

In the example, eight of nine stable four-component totals include a recorded structural rise. Five are on clear matched fields, one coincides with an improving view and two lack these comparisons. Four of the five clear rises survive masked review. The fifth lacks confirmation of masking. Counting one newly clear pair as a causal explanation would exceed what the evidence supports. There are no data here on true lesion onset.

## Conditions on every comparison

* Match each date’s view to its own original acquisition, then require a shared, nonempty region identifier between dates. The study must have verified that the region covers the entire field used in the score. Code labels alone cannot verify this.
* Compare clear at both visits, impaired to clear, and clear to impaired. Impaired includes partial or lost. A lost field with no documented location stays outside the matched transition. A missing image, mismatched key or two impaired views cannot enter these three rows. Other categories remain in the [full report](README.md).
* Count a pair of original structure scores only if both are numeric grades from 0 through 4. A blank or loss code 5 is missing for that comparison. An original numeric score on a field independently judged lost is a discrepancy for source review. Preserve it as recorded and never allow it to corroborate a rise. Only two independently clear matched fields with masked, qualifying readings can do that.
* Under `fundus` and `without_structure`, each direction has prefixes `clear`, `impaired_to_clear` and `clear_to_impaired`. Append `_pairs`, `_structural_pairs` or `_rises` in the aggregate JSON. Each value counts eyes and distinct animals. Use the second denominator for the frequency of recorded rises. Zero qualifying pairs leaves that frequency undefined.

[Python checks](test_visibility.py) · [Independent SQL](independent.py) · [Python and browser calculations](Parity.md) · [Definition of recordability](../validation/animal/recordability.md)
