# Faster shortest paths under a fixed arrival cost

[Reference tree](https://github.com/beta-cygnus/uveitis-research/tree/843384548eb225cfb5515c33370971daec12f724) · [Independent tests](test_paths.py) · [Full comparison](compare.py) · [Timing plan](PLAN.md)

Each allowed transition into a particular state adds the same nonnegative fee. The allowed transitions depend on the immediately preceding state, arrival state, fixed interval mask and case. That permits retiring a destination as soon as the **first admissible predecessor** is popped in increasing cost order. Any later predecessor has at least that cost and adds the same fee. Keep a destination pending when an earlier edge is forbidden. Filter the final layer using the pre-existing terminal count.

Within each intermediate layer, order tied prefixes by their entire trail to preserve the least trail into each arrival. The earlier layer comes first on equal cost, including zero-fee edges. On the final layer preserve the original state-then-trail tie break. This is essential for returning the same example paths. A model that charges different fees by predecessor, admits negative fees or tests earlier history would need a new search argument.

The checker compared all 1,008 calls. It reproduced 944 feasible minimum-cost paths with their complete trails and 64 infeasible decisions. All 384 exported rows matched. [Three tests](test_paths.py) compare 120 synthetic cases against a search retaining all offers. Reversing layer order gives another 120 comparisons. The tests include two histories where changing the tie rule changes the answer.

In four isolated comparisons, original search times were 2.7108, 2.0331, 2.2253 and 2.1906 seconds. Corresponding candidate times were 0.3533, 0.4112, 0.3585 and 0.3287 seconds. The ratio of medians was 6.20× for the search and 5.32× for the search and its original tests together. These are exploratory per-process comparisons. Use the fixed four-worker comparison to evaluate the effect on the project.
