# Why the worst-case eye count differs from the interval count

For the [fixed schedules](../cost.csv), a visit retrieves both eyes of one mouse in one week. A window is covered if both endpoints are retrieved. An event is a vitreous decrease with a structural increase of at least one category **in the same eye**. The calculation assumes exact recorded grades, allows opposing changes and uses the [original caps and terminal constraint](../Possible.md).

Let W be the number of covered candidate windows. With brackets worth 1 when true and 0 otherwise, the exact maximum number of missed eye events is

```text
50 − W
+ [M2 weeks 2–3 uncovered]
+ [M4 weeks 8–9 covered and 9–10 uncovered].
```

**Why this works.** There are 50 possible windows. Only M2 weeks 2–3 and M4 weeks 9–10 can each contain two events. In M4 the bilateral vitreous grade at week 8 is 1. A drop at weeks 8–9 needs a zero in that eye at week 9. A double event at weeks 9–10 requires both eyes above zero at week 9. Those two maxima therefore conflict.

Enumerating the allowed grade pairs at every visit confirms two complete alternatives. All other windows reach their local maxima together, including the M2 double. In the conflicting M4 windows the counts can be either (1, 1) or (0, 2). If both are missed the maximum remains two. If only the latter is missed, it can contribute two rather than one. These witnesses attain the formula for any schedule. They are possibilities, not observations.

## Cost of requiring M4 weeks 7–8

For a budget b from **2 through 11** visits, at most b − 1 windows can be covered. Reading M2 weeks 2 through b + 1 reaches that limit and covers its double. Worst loss is 51 − b. Requiring the forced M4 example adds one missed eye event in the worst case. Either M2’s double is left out or the reads form at least two runs.

* With two or three visits, take M4 weeks 7–8 or 6–8. Taking 7–9 instead at budget three leaves the M4 double uncovered after covering its preceding window, incurring the extra penalty.
* For four through nine visits, end a contiguous M4 run at week 10. For ten or eleven, add M2 weeks 2–3 to an eight- or nine-visit M4 run ending at 10.

The extra cost recurs at **21 and 22**. M2 and M5 each have an 11-visit candidate run. The longest run through the M4 anchor has nine visits. Two runs including it can use only 20 candidate visits. The anchor costs one window at these budgets. All other feasible budgets have equal optimal worst loss with and without that requirement. Requiring an actual counterexample and minimizing worst-case omissions answer different questions.

## Replay

Run `python -B bridge/proof/replay.py` from the project root. The standard-library script reads only [the projected totals](../../components/projection.csv) and the comparison table. It verifies the two witnesses by retaining feasible endpoint allocations one week at a time. An independent optimization considers both choices at each of 72 visits. It tracks expenditure, the preceding choice, mouse representation and whether M4 weeks 8–9 were covered. The script compares all 264 rows, including every visit list and tie-break field. There are no probabilities or estimates of minutes saved.
