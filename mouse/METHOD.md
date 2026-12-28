# Counting without eye labels

Read [the plan and post hoc extension](PLAN.md) before interpreting the results. Inputs are [four rows of printed means](means.csv) from paragraphs P19–P21 of the [author manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml), with P18 and Figure 4 for units. Each row has two imaging grades from 0 to 4 and the mean change in dark-adapted b-wave amplitude relative to week 0 in µV. Allow ±0.05 around each mean, including both endpoints. No inference is made about the exact rounding convention.

## Feasible grade changes

For complete pairs, the average of five bilateral averages equals the average of the ten eye values. Bounds are evaluated separately for each of those two populations. A count over ten eyes assumes a common set of ten complete eyes. With only sums constrained, any grouping into pairs preserves those sums. In the `bounded` calculation scores are real numbers in [0,4]. In `whole_eye` eye grades are integers and bilateral means are multiples of 0.5. Every such bilateral value can be realized by two integer eye grades. The second scale is conditional because the authors describe an adapted OCT scale.

For n units let x be the largest permitted week 8 sum and y the smallest week 12 sum, respecting the grade grid. All four imaging comparisons have 0 < x < y < 4n. Zero declines are feasible. For k declines, the largest week 8 allocation to those k units is A = min(4k, x). Their smallest week 12 allocation is B = max(0, y − 4(n − k)). These choices maximize the room for declines.

* With real scores k declines are possible when A > B. Assign the two totals evenly within each of the two sets. The remaining units have nondecreasing totals and neither exceeds capacity.
* On a grid of step q, require A − B ≥ kq. Start with the week 12 declining-set total distributed within [0, 4 − q] and add at least one step per unit to reach A. The rest can be assigned nondecreasing scores because their week 12 total exceeds their week 8 total and fits. The tests independently enumerate all possible counts using pairs of integer eye scores or pairs of bilateral sums.

The fewest strictly positive week 12 grades is ceil(y/4). To maximize positives on a grid, spend at least q per positive using the largest allowed total. For integer eye grades with total T, between max(0, T − 3n) and floor(T/4) eyes can score 4. The week 12 totals are unique on this grid. A score of 4 is not a damage-specific label.

## Electrical responses and overlap

The ERG changes may have either sign with no individual magnitude bound. For a negative mean between 1 and n units can be negative. For a positive mean between 0 and n−1 can be negative. These bounds are attainable by varying magnitudes. They also apply to the difference of the two changes, whose mean has rounding allowance ±0.10. Both visit means can be preserved by choosing an initial allocation and adding changes with the required total.

Counts from separate marginal constraints can be aligned arbitrarily because there is no individual linking information in these means. For r sets with count intervals [Lᵢ, Uᵢ], their intersection ranges from max(0, ΣLᵢ − (r−1)n) to min(Uᵢ). For the lower bound spread the complements across as many units as possible. For the upper bound nest the sets. This requires no statistical independence. Only one reported event is optimized at a time. Extrema in different rows need not hold simultaneously. Complete figure margins, other summary statistics or physiological limits could shrink these ranges.

In [bounds.csv](bounds.csv), `positive_12` means strictly above zero at week 12. `both_positive_12` requires both imaging scores and `both_positive_low_12` adds a negative ERG change from baseline. `fall` means strictly lower at week 12 than week 8. `low_12` or `low_both` means a negative ERG change at week 12 or at both visits respectively. `oct_maximum_12` counts OCT scores of 4 under the conditional integer scale.

## Minimum SEM if there is no three-way overlap

Let the five bilateral ERG changes have mean −d, with d ≥ 94.05 µV in the reported Reg-2.3 week 12 interval. Suppose at most m of the five values can be negative. To minimize their sum of squares at fixed mean, place all nonnegative values at zero and distribute the deficit equally among m negative values. This follows from convexity or the sum-of-squares inequality. A conventional sample SEM has square equal to the sum of squared deviations divided by 5 × 4. It is therefore at least d × √((5−m)/(4m)).

For zero eye-level overlap, at most three eyes can be negative. Every mouse with negative average needs at least one negative eye, so m ≤ 3. For zero mouse-level overlap, m ≤ 1. The calculations assume the displayed SEM is the conventional sample SEM over five bilateral averages. No independence or distributional assumptions are needed for this arithmetic constraint. Model-adjusted errors, SD, errors over ten eyes or unequal pairing would require a different calculation.
