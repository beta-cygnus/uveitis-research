# Can every visit share one baseline?

**Use this when two or three later visits rely on the same original reading.** A [separate comparison](README.md) may choose a different value inside the baseline uncertainty interval each time. This optional check requires one baseline for each eye and strength across all dates. Neither test attributes a difference to disease or to a recording artifact.

Use the same [local CSV rules and stop conditions](README.md). Verify the original eye, polarity, recording context, marked traces, strengths and visit-0 reference. The program cannot recover missing links. Both limits are hypothetical unless supported independently.

## Run offline

From this directory use standard Python 3.12 and the adjacent [single-visit solver](../observed/README.md).

```text
python -B -S joint.py fictional_joint.csv --offset-uv 20 --error-pct 10
python -B -S joint.py fictional_cycle.csv --offset-uv 10 --error-pct 10
python -B -S test_joint.py
```

Both files are fictional. Substitute one authorized CSV and prespecified limits. The command prints counts only. Add `--json` for exact limit strings and aggregate eye and animal counts.

| Result | Meaning at these limits |
|---|---|
| `joint_fit` | A single set of starting values works across all visits. |
| `separate_only` | Each later visit works separately, but no shared baseline works. Check which original readings and exclusions were used. |
| `separate_failure` | Even the separate screen fails on at least one visit. |

Each eye contributes once. An animal can appear in two categories. Zero error treats printed values as exact. At zero error or with only one later visit, separate and joint results must agree.

## Why the extra test matters

**Reversal.** In the [first example](fictional_joint.csv), (a,b) = (100,102) µV initially, followed by (100,140) and (140,100). The second strength doubles each value. At 10% each comparison can fit with zero shifts. But the fitted difference B−A must be positive at one later visit and negative at the other. Any positive gain preserves the baseline sign because a common shift cancels. At exactly 1/6 relative allowance, all three pairs can be (120,120) at the first strength and double that at the second.

**Cycle.** In the [second example](fictional_cycle.csv), every b value is twice the corresponding a. Each two-visit comparison works at 10% with shifts up to 10 µV. At a plotted a of x the fitted difference lies in [70x/99, 130x/99]. Thus 9 outranks 4 in all cases. The three visits demand D₂ > D₁, D₃ > D₂, D₁ > D₃ for the baseline differences indexed by strength. This is impossible even with arbitrary shifts. Checking only the signs misses this conflict.

The [unrestricted-shift check](Free.md) gives a distinct example where a finite shift limit determines the outcome. An [independent linear program](LP.md) tests both implementations on measured and synthetic examples.

## Exact verification

For each strength let A,B be positive baseline amplitudes. At later visit v a single positive gain g applies across strengths, but the common trough shift u can vary by strength within ±U. Independent reported-value bounds are m/(1+e) to m/(1−e) at **every** visit. For a later fitted pair of intervals [a,b] and [c,d] write q = 1/g. Eliminate the shift by intersecting its limits with the two measured intervals.

```text
q(a−U) ≤ A   ≤ q(b+U)
q(c−U) ≤ B   ≤ q(d+U)
q(a−d) ≤ A−B ≤ q(b−c)
```

Include the baseline with q=1 and U=0. Intersect these three intervals over all dates. Each must be nonempty and the A−B interval must meet the difference of the other two. This is sufficient because the attainable differences of two closed intervals cover the full range between their extremes. Comparing all participating endpoints leaves only linear inequalities in the later q values. The positive lower baseline A bound forces q ≥ A_lower/(b+U) > 0.

The exact integer pivot search checks each success by reconstructing A,B, gains and shifts and evaluating the original inequalities. Each rejection is checked by combining nonnegative constraint slacks to a strictly negative constant. No raw records or fitted values are exported.

At most three later visits, 16 strengths and 2,048 data rows are accepted. This leaves at most three variables and 2,816 inequalities per eye before redundancy removal. A 256-iteration limit applies per eye. Invalid input, hitting that limit or a failed certificate stops the entire run with status 2 and no fit summary. No dates are dropped.
