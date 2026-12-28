# One uncertain grade can expand the review list

**The 39-visit first pass relies on exact recorded grades.** If the target is a possible rise in an underlying structural category despite one unknown under-read, the most favorable safe review needs 51 visits. It could require 65 of the 72. If the error cannot grow as the vitreous grade falls, the earlier 39–58 range applies.

| Assumption | Candidate intervals | Fixed list, visits | Adaptive visits | Most positive intervals together |
|---|---:|---:|---:|---:|
| Recorded S capped at 3, six terminal grade-3 eyes | 50 | 58 | 39–58 | 50 |
| Drop terminal count alone | 50 | 58 | 39–58 | 50 |
| Raise recorded S cap to 4 and drop terminal count | 51 | 60 | 41–60 | 51 |
| Original cap and terminal count, one possible under-read | 55 | 65 | 51–65 | 51 |
| Also forbid a larger under-read when V falls | 50 | 58 | 39–58 | 50 |

One interval is an adjacent pair of mouse-weeks. It counts once if either eye qualifies. A visit includes both eyes. The final column maximizes the number of positive intervals in one complete history, with the same grades at shared weeks.

## What can change?

Use the [original model](README.md) and allow a hypothetical structural grade S + U, capped at 4. U is zero except possibly at one eye-visit in the entire cohort. There it may be 1 only if vitreous grade V is at least 2. V is recorded, and the terminal constraint applies to recorded S. This tests a possible recording error. V does not measure visual clarity.

For a same-eye V fall and S rise of at least one category each, increasing the earlier S cannot create a rise. An error can add an event only when S was tied and the later visit permits U = 1. If U cannot increase as V falls, a rise in S + U requires a recorded S rise. Since no error is also allowed, the possible set is then unchanged.

The unrestricted error adds five candidate intervals. They are M1 weeks 4–5, M3 2–3 and 3–4, M4 11–12 and M6 2–3. They add seven visits to the fixed list. At most **one** newly eligible interval can become positive in the same history. A reviewer who does not know the error location must allow for all five.

For example, M4 ends with S totals of 6 at weeks 11 and 12. Under the observed cap of 3, both eyes are at 3 at both visits. A possible V split is (3, 2) followed by (2, 1). In the first eye a later under-read would allow S + U to rise from 3 to 4. The direction restriction excludes that explanation. Separately, allowing an observed cap of 4 without assuming any error permits those same bilateral S totals to hide a rise.

## What a visit reveals

Retrieval reveals the recorded V and S on both sides. It does **not** reveal which grade, if any, was under-read. Both endpoints of every still-possible event must be inspected. If adjudication could actually establish the error location or certify readings as error-free, this would be a different decision problem. Even all records may fail to identify the true event.

Under the unrestricted error, begin with the 65 candidates and defer these 14 weeks.

| Mouse | Deferred weeks |
|---|---|
| M1 | 4, 6 |
| M2 | 6, 9 |
| M3 | 5, 9 |
| M4 | 2, 10 |
| M5 | 2, 12 |
| M6 | 2, 4, 10, 12 |

Apply the [neighbor rule](README.md) with the additional eligible later-tie possibility. A deferred visit is needed if either neighbor still permits an event. Between 0 and 14 additions are possible. There is no estimate of their frequency or the time required.

## Check

Run `python -B bridge/adaptive/stress.py` from the project root. The script checks the local tie rule by direct enumeration. It tests every set of visits that might remain unread and verifies the displayed first pass attains the favorable bound. For the worst case it finds a single recorded profile in which every candidate visit touches a potentially positive interval. The error location may differ between these possibilities. A separate path calculation enforces one shared error budget across all six mice for the simultaneous maximum.
