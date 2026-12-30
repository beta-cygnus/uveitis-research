# What if peaks can be negative?

[Subdivision](README.md) also works without a peak sign restriction, omitting the gain changes used to tighten Y. For Mdx the first reading leaves **at most 95** splits, including the [signed example](../third/fourfit/README.md). The second leaves **none**. Requiring one set of points to agree with both readings also excludes every split.

| Mdx, four pixels | Extra allowance in X, µV | After slopes | After ordering | After subdivision |
|---|---:|---:|---:|---:|
| Reading 1 | 0 | 315 | 282 | 95 |
| Reading 2 | 0 | 14 | 10 | 0 |
| Reading 2 | 0.07 | 23 | 17 | 0 |
| Both readings | 0.28 | 48 | 34 | 0 |

The last two rows allow gain changes. Evaluate both X and Y at week-8 gains and let δ be the largest absolute change in h = 1/g across mice. A fit requires X ≤ δ Σ |s A₁₂ − 20|, by the [movement inequality](../third/Movement.md). For Mdx the sum is below 700 µV for each reading. Thus under reading 2 a fit would require δ > 0.0001. Requiring agreement with both readings raises this necessary bound to δ > 0.0004. These bounds concern Mdx only. The [first reading alone](../third/fourfit/README.md) permits zero drift.

For the sum, take the ten largest control starts divided by five and add each group's largest possible mean a change. Use the smallest control start with the two smallest possible changes to lower-bound each mouse's A₁₂ by m in its group. Because |s A₁₂ − 20| = A₁₂ − 20s + 2 max(0,20s − A₁₂), the signed constants cancel and adding 2 max(0,20s − m) for each group is conservative. [signed.py](signed.py) computes this adjustment and repeats the same filters after subtracting the stated allowance from X. The [proof command](proof.py) includes all four rows.

These are conditional mathematical thresholds. The chart does not measure drift, establish those tight upper limits or supply independent replication.
