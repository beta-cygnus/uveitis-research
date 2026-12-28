# How much horizontal movement would be needed?

**A magnitude test needs an extra shape assumption.** With up to 10% relative error on each observation and a delivered-input change within ±10%, **1, 2 or 3 of 10 eye profiles** fit a shared response curve as the hypothetical upper log-slope K rises from 1 to 2 to 4. With the wider range from half to twice the input, the same three profiles fit at every K tested. All three require a decrease in input. This is a sensitivity check on a rabbit recording series, with no measured optical change or slope calibration.

The [order-only check](Checks.md) cannot resolve shift size within the gaps on this grid. Here the positive response F is continuous and for any inputs v ≥ u > 0 obeys

```text
1 ≤ F(v)/F(u) ≤ (v/u)^K.
```

This bounds the slope of log response against log input between 0 and K in the finite-difference sense. It allows flat regions and corners. Vertical gain is fixed at 1. A single factor q multiplies all later inputs in one eye. The curve and q may differ between eyes. Finite slope caps and the narrow q range are exploratory assumptions added after the [original plan](../leads/PLAN.md).

## Rabbit control

Use blocks 1 and 2 under the study key from [Bach’s deposited amplitudes](https://doi.org/10.6084/m9.figshare.4246982.v1), with strengths 0.1, 0.3, 1, 3 and 10 cd·s/m². Entries count eye profiles. Parentheses give distinct animals contributing at least one compatible profile. The ten eyes belong to five animals. The last column omits both disputed identifiers, leaving six eyes of three animals. See [record linkage and quality limitations](../../repeat/Audit.md).

| Error | K | Both visits fit separately | q = 1 | q in [1,2] | q in [0.5,2] | q in [0.9,1.1] | Narrow, retained six |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5% | 1 | 3 | 0 | 0 | 1 (1) | 0 (0) | 0 |
| 5% | 2 | 3 | 0 | 0 | 1 (1) | 1 (1) | 1 |
| 5% | 4 | 3 | 0 | 0 | 1 (1) | 1 (1) | 1 |
| 10% | 1 | 4 | 0 | 0 | 3 (2) | 1 (1) | 0 |
| 10% | 2 | 4 | 0 | 0 | 3 (2) | 2 (2) | 1 |
| 10% | 4 | 4 | 0 | 0 | 3 (2) | 3 (2) | 1 |
| 20% | 1 | 7 | 2 | 2 | 4 (2) | 2 (2) | 1 |
| 20% | 2 | 8 | 2 | 2 | 4 (2) | 4 (2) | 2 |
| 20% | 4 | 8 | 2 | 2 | 4 (2) | 4 (2) | 2 |

The first count allows each visit its own curve. At 10% error six eyes fail at this stage, before the choice of q matters. Three of the remaining four fit across visits in the broad range. Failure within a visit calls for scrutiny of the branch assumption and peak quality. It cannot support an inference of tissue loss. Compatibility across visits gives no proof that optical transmission changed.

**A checkable boundary.** At strength 0.1 the [projected table](../../repeat/pairs.csv) gives 220.67 then 161.90 µV for study rank 5, right eye. At 10% error the later upper limit is below the earlier lower limit. Thus

```text
q^K ≤ (161.90 / 220.67) × (1.10 / 0.90) = 178090 / 198603.
```

This upper limit is achievable with the other four measurements included at both visits. For K = 1 it requires q ≤ 0.89671 approximately. For K = 2 it allows q up to about 0.94695. A lower bound of 0.9 therefore changes the verdict. A defensible bound on the shift and response shape would require separate evidence.

## Exact test

An observed peak m equals the true peak times (1 + δ), with |δ| ≤ e < 1. Its allowed true values are [L,U] = [m/(1+e), m/(1−e)]. Use effective inputs z equal to s for the first visit and q·s for the second. If Lᵢ > Uⱼ, observation i must have a larger input and

```text
(zᵢ/zⱼ)^K ≥ Lᵢ/Uⱼ.
```

Within a visit q cancels. When i is later and j earlier, this yields q^K ≥ (sⱼ/sᵢ)^K Lᵢ/Uⱼ. When i is earlier and j later it gives q^K ≤ (sᵢ/sⱼ)^K Uⱼ/Lᵢ. Intersect all bounds with the stated q range raised to K. A singleton is allowed. Conflicting boxes at equal effective input fail and touching boxes can meet.

The conditions suffice. For each admissible q construct

```text
F(z) = max over i of Lᵢ × min(1, (z/zᵢ)^K).
```

Every term is positive, nondecreasing and satisfies the stated growth bound, so their maximum does too. At each zⱼ its own term reaches Lⱼ. Every other term is ≤ Uⱼ by the pair inequalities or by Lᵢ ≤ Uⱼ. Thus all boxes hold simultaneously.

Run `python -B -S validation/profiles/slope.py`. The [script](slope.py) uses exact fractions. `accepted(strengths,x,y,qmin,qmax,e,k)` returns inclusive endpoints for **q raised to k**, or `None`. `within(strengths,x,y,e,k)` checks both visits separately. Use a positive integer k. For one noise-free strength, peaks 1 then 2 require q^K ≥ 2. K = 2 admits q = 1.5 and excludes q = 1.4. Checks include these bounds, ties, reversal, steep or falling profiles, direct curve construction and replay of the table.
