# How much can remain hidden with the entire recorded table fixed?

**Two readers, a comparable-field flag and even a known response loss do not identify when a structural finding arose.** In the balanced fictional example, the same 402 qualifying losses can include 0–126 previously hidden findings under whole-slot accounting. The factorized example gives 24. These are deterministic possibilities, with no animal or sampling interpretation.

## What stays fixed

Take all 4,096 candidates as having a qualifying vitreous decline. Mark a finding **hidden** if the apparent structural rise represents an earlier finding missed at first observation. Field pass is the recorded decision. If it certified perfect detection by definition, hidden findings among passes would be ruled out by assumption.

Keep all 32 cells of reader A × reader B × field pass × vertical response loss × technical acceptance unchanged, including the loss status that would ordinarily be unknown for rejected recordings. Each reader flag means endorsing the rise. No animal identities, reasons for failed checks, image measurements or specific trace values are modeled here.

Also keep **within each latent class** the two readers' joint table, the field-pass count, the vertical-loss count and the acceptance fraction within every reader-pair × field × loss cell. Half of losses and three quarters of other profiles are accepted. Allow the readers' joint verdict, the pass flag and loss to depend on one another within class. The construction changes only the latent assignment. If class-specific loss fractions of 3/4 and 1/4 were known to persist **after selection**, 804 losses among 1,200 would instead fix the hidden count at 192.

| Fixed subset | Total | Hidden under factorization | Smallest to largest hidden with whole slots |
|---|---:|---:|---:|
| Both endorse and field passes | 1,200 | 192 | 0–368 |
| Also technically accepted | 699 | 132 | 0–276 |
| Also has vertical loss | 402 | 24 | 0–126 |

## Why the limits are sharp

Let h be the hidden count among the 1,200. Of 2,048 genuine changes, 1,344 receive both endorsements and 1,536 pass the field check. At least 832 must satisfy both, giving h ≤ 368. At most three quarters of h can be accepted.

Of 2,048 hidden findings, 768 receive both endorsements and 512 pass. Thus 768+h are outside **both** gates. Among all candidates outside both gates, only 764 lack loss. At least 4+h hidden losses lie there. The total hidden loss count is 512, so selected hidden losses cannot exceed min(h, 508−h) ≤ 254. Halving gives 127 if weights can split.

Achieving 254 forces h = 254. Then all 514 hidden cases with both endorsements but a failed field would lack loss. Exactly 3/4 accepted would require 385.5 whole slots. Hence 126 is the integer limit. Two half-weight copies of each slot permit 127. The distinction comes solely from imposing exact fractions in every cell.

Run `python -B -S ambiguity.py` here. Explicit assignments attain each endpoint separately. The checker retains each slot's five codes and verifies the class margins and conditional acceptance fractions. A genuinely independent prior view or a justified bound on detection failures would add information that re-counting the same flags cannot.

## Separate grid check

Run `python -B -S verify_tables.py` here to check all 972 selection settings and 112 signal settings against the parent CSVs. It enumerates feasible two-by-two reader and field tables within class. For the fictional signals, tenfold spacing and input factors in [0.5, 2] give only two strict input orders. The tie at 1 adds constraints. Running interval bounds check each order directly. In this grid, when a fixed scale fails and decreased input is allowed, setting the input factor to 0.5 and the scale to the nominal later dimmest peak divided by 42 always yields a feasible increasing-scale example. With nondecreasing input, a same-strength decrease rules out every scale at least one in each rejected case. These checks depend on the specified grid and noise bounds. They neither validate the response model biologically nor give independent samples.
