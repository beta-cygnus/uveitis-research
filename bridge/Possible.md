# How much of this archive could a reviewer safely skip?

For a fixed list based solely on recorded bilateral sums, **50 of 66 weekly intervals must remain on the list** to cover every possible same-eye vitreous decrease with a structural increase. Checking both endpoints would touch 58 distinct mouse-weeks out of 72. This exploratory calculation uses the same six [Shome et al. mice](https://doi.org/10.3390/biomedicines11072022) as the [tie check](Ties.md). It assumes correct category readings and counts each interval once even if both eyes qualify.

## An inexpensive test

For a bilateral sum x and eye cap c, a specified eye can have any integer grade from max(0, x − c) through min(c, x). Keep the interval if **both** tests pass.

1. The maximum earlier vitreous grade exceeds the minimum later one.
2. The maximum later structural grade exceeds the minimum earlier one.

Use cap 4 for vitreous and 3 for recorded structure. The terminal requirement of six grade-3 eyes restricts M6 at week 12 to structural grades 1 and 2, so its maximum is 2. We allow opposing changes across eyes. No visibility correction is made. Because the two components have independent allocation constraints, their qualifying extremes can occur in the same eye. This is a feasibility argument about sums, without a statistical independence assumption.

| Fixed review list | Intervals reviewed | Possible intervals covered | Possible intervals omitted |
| --- | ---: | ---: | ---: |
| Six-component total declined | 12 | 10 | 40 |
| Six-component total declined or tied | 17 | 15 | 35 |
| Fundus subtotal declined or tied | 15 | 12 | 38 |
| Bilateral vitreous decreased | 23 | 19 | 31 |
| Both bilateral changes present | 7 | 7 | 43 |
| Either eye could qualify | 50 | 50 | 0 |

## Why the limits matter

Each candidate extends to a complete allocation. In fact, **one feasible history hits every candidate simultaneously**. A different feasible history hits only M4 at weeks 7–8. Thus omitting even one candidate can miss an event. The last column is attainable in the worst case. It does not estimate actual misses. Reviewing the forced M4 interval alone addresses the narrower question of whether a same-eye counterexample must exist. Identifying the side or assessing comparable image fields would require source records.

The [checker](possible.py) enumerates the legal terminal combinations and verifies that the allowed end states can combine freely across mice in these data. At each transition it compares the two inequalities with exhaustive paired-eye allocations. It then retains reachable end states along two paths, requiring an event on every possible interval in one search and only on forced intervals in the other. Shared visits retain the same grades throughout each history. Relaxing the structural cap to 4 and dropping the terminal count adds M4 weeks 11–12, giving 51 intervals and 60 mouse-weeks. This exercise makes no inference about unobserved pathology or functional loss.

Run `python -B bridge/possible.py` using the [projected totals](../components/projection.csv). The output includes all candidate start weeks by mouse.
