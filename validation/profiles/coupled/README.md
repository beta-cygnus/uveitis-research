# Can two waves rule out a common recording gain?

**Sometimes, if the input shift is bounded.** The useful result is `no_shared_g`. The two recorded waves can then fit one input shift with different gains, yet no allowed shift works with one common gain. This challenges a specific explanation for those peaks. It cannot identify the cause of the difference, rule out other measurement problems or localize injury.

Start with positive amplitudes from two waves at the same strengths in both recordings of one eye. Check each amplitude convention, the technical acceptability of the records and the plausibility of a nondecreasing response on that range. Choose the shift bounds and error tolerance with independent justification. A failure of within-recording order comes before any claim about a gain change. Wave-specific peak detection or an omitted nonmonotonic segment could change the result.

[Real rabbit control](Rabbit.md) · [Independent reverse calculation](Reverse.md) · [Offline walkthrough](../../../Profiles.md) · [Protocol](PLAN.md)

## A structural limit

If the allowed input ratio q includes **any** value strictly above the strongest/weakest strength ratio, every ordered pair of profiles admits a common gain. All second-recording inputs then lie above all first-recording inputs. A sufficiently small positive gain makes either wave's second peaks large enough after division by gain. One gain can satisfy both. Below the reciprocal ratio the reverse construction uses a sufficiently large gain. At exact equality the overlapping inputs impose ties, so the strict inequalities matter.

Thus, with completely unrestricted input shift and scale this test cannot rule out common gain after the ordering checks pass. An archive would need independent limits on at least one of these quantities. Nominal flash settings alone need not bound effective input.

## Synthetic example

Use strengths (1, 3), horizontal ratio q in [0.5, 2], and positive peak magnitudes in arbitrary units.

| Wave | First | Second |
|---|---|---|
| A | 2, 4 | 1, 2 |
| B | 2, 4 | 3, 6 |

With no error, each wave separately permits unchanged gain. A requires q < 1 for that choice and B requires q > 1. At **every** allowed q separate gains work. For instance, gains 0.5 and 1.5 fit at q = 1. No common gain works anywhere at zero error.

| Allowed deviation per peak | Admissible common gains | Verdict |
|---|---|---|
| 10% | Empty | `no_shared_g` |
| 11% | [89/148, 111/178] or [89/74, 111/89] | `free_only` |
| 20% | [1/2, 3/4] or [1, 3/2] | `unit` |

To check the boundary, write h = (1+e)/(1−e). For q < 1 the zero-error gain intervals are [1/2, 1] and [3/2, 3]. For q > 1 both intervals halve. Divide lower limits by h and multiply upper limits by h. Overlap starts when h² ≥ 3/2, just above 10% error. At q = 1 both orderings apply simultaneously. At 11%, gains above and below one are feasible yet unity is excluded. Joining the two bands across the gap would reverse the conclusion. The first feasible unity fit needs h = 3/2, or 20% error.

## Method

Each wave has its own positive nondecreasing function, unchanged between recordings. The second curve is evaluated at q times each strength and multiplied by a gain. Both waves share q. The [single-wave model](../Method.md) permits each observation to differ from its true amplitude by a relative deviation of at most e. This is a sensitivity calculation without a probability model.

[Python solver](pair.py) aligns the two [single-wave](../profile_bounds.py) partitions of q. Identical strengths guarantee identical crossing points. Each cell is an interval of unchanged input ordering or a singleton enforcing exact ties. At that q, each wave has a feasible gain interval or no solution. Separate gains work precisely when both intervals are nonempty in the same cell. A common gain works precisely in their intersection. These conditions suffice because the two curves can be constructed independently conditional on q and gains. Only **after** intersection do we take the union across cells. Intersecting the two marginal unions instead would permit different shifts.

| Status, in evaluation order | Meaning |
|---|---|
| `order` | At least one wave fails a within-recording ordering check. |
| `single` | A wave permits no gain at any allowed shift even though internal order passes. |
| `no_shared_q` | Each wave fits separately but no single shift serves both. |
| `no_shared_g` | A shared shift works with separate scales only. |
| `free_only` | Some shared shift and common gain fit, excluding unity. |
| `unit` | A shared shift works with gain one. Other gains may also fit. |

## Reproduce

Run `python -B -S validation/profiles/coupled/test_pair.py` from the repository root. For interactive use from `validation/profiles/` with Python 3.11+ use

```python
from coupled.pair import analyze
r = analyze([1,3], [2,4], [1,2], [2,4], [3,6], "0.5", 2, "0.11")
print(r.status, r.gains)
```

Arguments are strengths, first and second peaks of A, first and second peaks of B, minimum and maximum q, then fractional error. Use exact decimal strings or fractions. The two-element `order` and `single` flags indicate failures by wave. A within-order failure preempts the single-wave scale flag for that wave. The booleans `separate`, `common` and `unit` indicate success under successively stricter shared-shift models. In `cells`, `a`, `b` and `common` hold the corresponding intervals or `None` for infeasible. An interval with lower bound 0 or upper bound `None` is open at zero or unbounded above.

The [browser and Node engine](pair.js) exposes `PairEngine.analyze({s,xa,ya,xb,yb,qmin,qmax,e})` in the browser or `require("./pair.js").analyze` in Node. Supply 2–16 increasing strengths and matching peaks as unsigned decimal strings with at most eight whole and six fractional digits, including decimal strings for both bounds and error. The engine returns the flags, status and common gain bands. The flags `below` and `above` test existence of common gains strictly below and above one. All decisions use exact integer arithmetic before interval endpoints are converted for display. An upper endpoint of `null` means unbounded.
