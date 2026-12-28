# Conditional calculations

## One ratio

Write effective input relative to the half-response point as x. The hypothetical noise-free amplitude is M xⁿ/(1+xⁿ), with reference saturation s = xⁿ/(1+xⁿ). The smaller input is qx with 0 ≤ q ≤ 1. Relative effective input combines several optical factors. Calling it transmission would require everything else to stay fixed.

With the same curve in both recordings, their true ratio and inverse are

```text
r = q^n / (1 − s + s q^n)
q = [r (1 − s) / (1 − s r)]^(1/n)
```

At s = 0 use the weak-input limit. Larger s requires greater input attenuation for the same response reduction. Exponents 0.7 and 1.3 bracket the illustrative unit slope. These choices have no inferred frequency or animal-specific validation.

An observed amplitude equals its ideal value times an unknown factor in [1−e, 1+e]. Let K = (1+e)/(1−e). If R is the observed ratio, r lies in [R/K, R K] intersected with [0,1]. Invert both endpoints to get the range of eligible loss 1−q. For R ≤ 1 the smallest symmetric per-reading allowance at unchanged input is (1−R)/(1+R). No distribution or equal error on the two readings is assumed.

In serial.csv, t1, t2 and t3 label the three observations in Table 54. The reported errors and losses are fractions. Column suffixes 0, 5, 10 and 20 are the per-reading allowances in percent. Each contrast stands alone. The grid does not require the same later saturation across different contrasts.

## All strengths in a pair

Let X and Y be reference and affected ideal amplitudes indexed by increasing nominal strength. At one fixed q and n, the ratio Y/X must be nondecreasing and no larger than 1. For measured ratios Rᵢ, a necessary noise bound satisfies K ≥ max Rᵢ and K² ≥ Rᵢ/Rⱼ whenever i ≤ j. The smallest e meeting these inequalities is `ratio_only_error`.

A stronger test uses the absolute readings. Put a = qⁿ, h = 1/M, b = (1−a)h. For u = 1/X and v = 1/Y the shared curve implies

```text
uᵢ = a vᵢ + b,   uᵢ ≥ h,   vᵢ ≥ h .
```

The ideal inverse amplitudes are nonincreasing with strength. For a measured positive amplitude D the allowed inverse range is [(1−e)/D, (1+e)/D]. Denote the resulting intervals by [U⁻,U⁺] and [V⁻,V⁺]. For each i ≤ j require U⁺ᵢ ≥ U⁻ⱼ, V⁺ᵢ ≥ V⁻ⱼ and

```text
U⁻ⱼ − a V⁺ᵢ ≤ b ≤ U⁺ᵢ − a V⁻ⱼ
0 ≤ b ≤ (1−a) min over all U⁺,V⁺ .
```

For fixed 0 < a < 1, these conditions ensure every earlier permissible upper endpoint of v reaches every later lower endpoint. Choosing the largest available v successively therefore constructs a monotone sequence. Comparing every lower and upper bound on b eliminates it and leaves linear inequalities in a. The code intersects those with [0,1] using rational arithmetic, then bisects e for 36 steps. This relaxed model admits ties, infinite ceilings and complete saturation as mathematical limits. In particular a lower limit a = 0 need not correspond to a feasible zero-light exposure at finite strengths. The minimum error is an infimum over this closed set.

In profiles.csv, b1–b3 are affected/reference ratios in source order. `profile_error` is the minimum common error allowance under the stronger test. Blank ranges mean no feasible profile at that tolerance. `min_a` and `max_a` bound the effective **power** qⁿ. They equal q only at unit slope. The tests cross-check fixed values using explicit feasible inverse-response sequences, generated curves and edge cases.
