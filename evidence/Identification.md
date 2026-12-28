# When additional strengths cannot identify local loss

**With only ordered effective inputs and an unknown response ceiling, optical attenuation plus a fixed fractional response loss can look exactly like stronger attenuation alone.** Even noiseless measurements at more strengths cannot resolve that ambiguity. This conditional result concerns two ways to generate the same recorded profiles.

## An exact example

All values here are invented. Earlier amplitudes of 25, 50 and 75 and later amplitudes of 75/7, 25 and 45 arise under both rows.

| Explanation | Earlier ceiling M | Powered input ratio T = qⁿ | Retained signal C | Earlier fractional saturation at amplitude 50 |
|---|---:|---:|---:|---:|
| Attenuation with loss | 100 | 1/2 | 3/4 | 1/2 |
| Attenuation alone | 125 | 3/8 | 1 | 2/5 |

The two explanations assign different earlier saturations to identical observations. A known ceiling or independently constrained relative input spacing could expose this difference.

## Why it works

Use the rising curve from [the optical model](../optics/METHOD.md). For a positive powered input `z`, effective light ratio `q`, exponent `n > 0` and `T = q^n`, assume a common gain across regions, an unchanged remainder and `C = 1−wL > 0` constant across strengths. Write ideal earlier and later amplitudes as `X` and `Y`.

```text
X = M z/(1+z)                    Y = C M T z/(1+T z)
1/X = CT / Y + (1−T)/M
```

For `0 < T < 1` and `0 < C ≤ 1`, set `C₀=1`, `T₀=CT`, `M₀=M(1−CT)/(1−T)`. The new ceiling is at least M. The positive inputs `z₀=X/(M₀−X)` preserve order. They reproduce each X, and the identical reciprocal line reproduces each Y. This reparameterization requires freedom to change input spacing. Independent optical limits could also exclude the new T₀.

For **improving light** (`T > 1`), two distinct earlier amplitudes fix the line. A finite pure-gain alternative exists exactly when every `Y > X`, because then the same formula gives `M₀ > max(X)`. An actual fall beyond error rules out unchanged responsiveness with improving light on this rising branch. At `T=1` and `C<1`, the constant lower ratio can be approached by attenuation as the alternative ceiling grows indefinitely. It cannot be matched exactly at two distinct strengths with a finite ceiling. Zero responses are outside this reciprocal calculation. Unequal regional gains, timing shifts or a changing response share void the simple line.

## A prediction worth testing once

For three comparable same-eye strengths, withhold the later middle amplitude. Given strictly ordered earlier amplitudes, put `u=1/X` and `v=1/Y`. The endpoints predict

```text
v₂ = v₁ + (u₂−u₁)(v₃−v₁)/(u₃−u₁)
```

Allow shared uncertainty in all readings and preserve the same value wherever a quantity reappears. Stop if ordering is unresolved or the feasible predictions cannot distinguish this curve from a constant ratio. A miss outside joint uncertainty rejects the stated model. A hit cannot establish the cause or separate `w` from `L`.

**The equine records fail the entry check.** [Eckenweiler §4.2, tables 13–39](https://edoc.ub.uni-muenchen.de/8806/1/Eckenweiler_Judith.pdf#page=96) provides seven fellow-eye comparisons. In source order, zero of seven reference b-wave profiles have `X₁ < X₂ < X₃`. The middle reading ties the last in I, falls below both in V and exceeds both in II, III, IV, VI and VII. Rounding or noise might contribute. The [single-eye repeat](../vet/README.md) supplies one strength. Neither source supports a same-eye middle-strength validation.

**Subsequent control check.** On the [external repeatability data](../validation/profiles/Control.md) nine eyes met the new prediction comparison’s entry conditions. The reciprocal estimate lost to a geometric-ratio baseline on all nine. This challenges its predictive use even in an adjacent animal dataset. No uveitis eye has been validated by this comparison.

Run `python -B identification.py` here with the standard library. It checks the example, 300 exact comparisons in 60 synthetic profiles, 180 interior predictions, limit cases and all seven reference orders from `../optics/optics.py`. The synthetic predictions verify arithmetic only.
