# Can all visits share one baseline, even with unlimited offsets?

**Checking every pair can still miss a contradiction.** The [two-visit calculator](README.md) can refit the baseline differently at each comparison when the error allowance is positive. This additional check requires one common fitted baseline per eye and strength. It allows a separate positive gain at each later visit and a separate, unrestricted offset at each strength and date, shared by both waves.

Failure rules out every finite offset cap under the same assumptions. A pass still needs a check at the intended cap. Neither result establishes the cause of a recording change. Use only matched strengths, accepted traces and consistent references.

## A three-visit example

These are **invented** a-wave magnitudes in µV. Use a 10% allowance per value. Make b either 16 times a throughout or twice a throughout. Every pair of visits passes the gain-only check in both examples.

| Visit | Strength 1 | Strength 2 | Strength 3 |
|---|---:|---:|---:|
| Baseline | 64 | 81 | 72 |
| Later 1 | 72 | 64 | 81 |
| Later 2 | 81 | 72 | 64 |

**With b=16a even unlimited offsets fail.** Write D=B−A for the fitted difference. At an a reading of 64, D is at most 16.7×64/0.99. At a reading of 81 it is at least 13.3×81/0.99, which is larger. An offset cancels in D and a positive gain preserves ordering across strengths. The three visits therefore force D₁<D₂, D₂<D₃ and D₃<D₁ on the same three baseline differences. All are positive. No sign reversal is needed.

**With b=2a unlimited offsets fit.** Choose fitted A=a and B=a+72 everywhere. A gain of one and offsets of at most 17 µV suffice. A small finite limit can still fail.

For example, let L=1280/9 and H=1620/11 be the largest fitted b at the low reading and the smallest at the high reading. The baseline ratio B₁/B₂ is at most L/H. With offset cap U<H, the two follow-ups each force a lower bound (H−U)/(L+U) on B₃/B₂ and B₁/B₃ respectively. Multiplying gives a necessary condition

`((H−U)/(L+U))² ≤ L/H`.

This fails at 3.787974 µV. The replay directly constructs all fitted values at 3.787975 µV. The tight numerical bracket tests software behavior only. These values have no calibration interpretation.

## Exact test with unrestricted offsets

For a reported pair a,b and error fraction e, let d=b−a and S=a+b. The fitted difference is in [(d−eS)/(1−e²), (d+eS)/(1−e²)]. Every point in that interval is attainable from the two measurement boxes. If differences agree after applying the gain, the offset required for A is also the offset required for B.

1. If all intervals for one strength include zero, choose zero difference throughout. Otherwise a visit forces the sign. Reject a contradictory interval and reverse all negative signs to work with positive magnitudes.
2. Denote these magnitudes at baseline by sᵢ. For a visit gain g, every active strength requires lᵢ ≤ g sᵢ ≤ hᵢ. Eliminate g by requiring sᵢ/sₖ ≤ hᵢ/lₖ for every lₖ>0. Keep the tightest bound over visits, including baseline.
3. Treat each bound as a directed edge k→i. A cycle with product below one is impossible. In its absence, minimum path products from a unit source satisfy all inequalities. Positive gains can be chosen by intersecting the resulting intervals. Absorb the baseline gain into the sᵢ and divide all gains by it so the initial gain is one.

[free.py](free.py) uses rational arithmetic, at most 16 strength nodes and O(visits × strengths² + strengths³) arithmetic operations. Call `free_fit(base, later, pct)` with one list of (A,B) pairs and a list of later lists in the same strength order, using positive integers or fractions and 0–50 percent. It returns a boolean and assumes prior linkage checks. Run `python -B -S free.py` to test these examples, zero and mixed signs, and 300 two-visit comparisons against the independent [pair calculation](../observed/README.md).
