# Can a first pass reduce the second one?

**Only sometimes.** The [fixed screen](../Possible.md) for the six Auckland mice leaves 58 of 72 bilateral visits to check. If extracting original side-specific grades costs time, one valid plan starts with 39. Depending on the actual grades it can require **anywhere from 0 to 19 additional visits**. There is no guaranteed saving beyond the original 14. These are logical bounds. No original side labels, times or probabilities were observed here.

## The review task

Keep every interval in which either eye has a vitreous grade V falling by at least one category and a structural grade S rising by at least one. Require both original visits for every such event. One visit means both eyes of one mouse in one week. This is narrower than checking the reliability of every image. If a clean, linked table is already available, use all rows directly.

Assume exact published bilateral sums at weeks 1–12, matched eye identities, V from 0 to 4, observed S from 0 to 3, six terminal eyes at S = 3 and no other restrictions on movement. The end totals force the two final S grades for M6 to be 1 and 2 in either order. If a grade is missing, the source does not reconcile or a new reader may change a sum, stop excluding records on this basis.

| Mouse | Read first, by week | Defer pending the first pass |
|---|---|---|
| M1 | 3, 7, 8, 9, 11, 12 | 4, 6, 10 |
| M2 | 2, 3, 4, 5, 7, 8, 10, 11 | 6, 9, 12 |
| M3 | 4, 6, 7, 8, 10, 11, 12 | 5, 9 |
| M4 | 3, 4, 5, 7, 8, 9 | 2, 6, 10 |
| M5 | 3, 4, 5, 7, 9, 10, 11 | 2, 6, 8, 12 |
| M6 | 5, 6, 7, 9, 11 | 4, 8, 10, 12 |

Every possible interval touches a first-pass visit. Compare each known eye with the legal range for that same eye at the deferred visit. For a grade sum x and cap c, the range is max(0, x − c) to min(c, x), subject to the M6 exception.

* For a deferred later week, check whether the minimum V is below the known V **and** the maximum S exceeds the known S.
* For a deferred earlier week, check whether the maximum V exceeds the known V **and** the minimum S is below the known S.

Retrieve the deferred visit if either eye passes both conditions on **either** adjacent interval. Count each visit once. Check the actual event on both sides for every retained interval, including intervals with both endpoints in the first batch.

**Hypothetical M5 example.** Week 7 has bilateral (V, S) = (6, 3). Suppose its two eyes were (2, 0) and (4, 3). Coming in, one cannot rise to S = 0 and the other cannot drop to V = 4. Going out, week 8 has V sum 6, so neither eye can end below 2. The second eye already has maximum S. Both adjacent intervals are ruled out. Swapping only the S grades reopens both possibilities. Weeks 6 and 8 also have other neighbors to check.

## Why 39 is a best case

At the end of any safe review, two unread visits cannot span a possible interval. Each read visit must also have one state ruling out **all** adjacent unread candidates together. These conditions suffice here because the visits have no further allocation constraints. Enumerating every unread subset per mouse permits at most 3, 3, 2, 3, 4 and 4 extra skips respectively. The displayed list attains all 19 in a favorable case. One different complete history has an event in all 50 possible intervals, forcing all 58 visits regardless of order. This does not optimize expected effort, demonstrate labor savings or extend to other scoring rules.

Run `python -B bridge/adaptive/certificate.py` from the project root. The standard-library script checks both bounds, every attainable second-stage count and the two hypothetical examples using [projected totals](../../components/projection.csv).
