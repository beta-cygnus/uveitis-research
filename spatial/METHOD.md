# Conditional response bounds

## Model

Choose the same eye, response component, units and comparable recordings. Normalize the early total amplitude to one. Assume two nonnegative contributions of fixed relative timing. Their shares are w for a region of interest and 1 − w for everything else. Later, local contribution before optics is w(1 − L) for fractional loss L. The remaining contribution is (1 − w)(1 + u) where −c ≤ u ≤ c.

For a hypothetical rising curve with fractional saturation s at the earlier visit and exponent n, let q be the later/earlier ratio of effective light. With a common response gain G, the recorded ratio is

```text
G(q) = qⁿ / (1 − s + s qⁿ)
r = G(q) × [1 − wL + (1 − w)u] × (1 + ε₁)/(1 + ε₀).
```

This keeps light, response, and recording factors distinct. Effective light here absorbs unknown optical factors. Neither graded vitreous activity nor apparent image quality determines q. Stability of pupil, adaptation, background, electrode and response shape would have to be addressed independently. There is no error distribution. These worst cases allow opposing extremes simultaneously.

## Bounds

Let A = G(q_low)(1 − e)/(1 + e), B = G(q_high)(1 + e)/(1 − e) and a = (1 − w)c. The exact possible range at fixed L is

```text
A(1 − wL − a) ≤ r ≤ B(1 − wL + a).
```

Both terms of the sum are nonnegative. The response is nondecreasing in q for the stated curve, so both extremes are attainable. Continuity on the whole rectangular parameter set gives every intermediate scalar value. For a specified observed r, intersect the following interval with [0, 1].

```text
(1 − a − r/A)/w ≤ L ≤ (1 + a − r/B)/w.
```

An empty intersection rejects this parameter set. A fall of at least τ is guaranteed only when L ≥ [1 + a − (1 − τ)/B]/w. A required value above one makes that guarantee impossible. The software reports a zero threshold if the nuisance ranges alone force the fall. These are marginal limits at one fixed w. Ruling out a region-only explanation normally needs a credible upper bound on w. Guaranteeing detection normally needs a lower bound. If the share is unconstrained the calculation gives little protection against local losses.

For r = 1, c = e = 0, a finite light ratio yielding exact equality is [(1 − s)/(1 − s − wL)]^(1/n), provided wL < 1 − s. A nonpositive denominator gives no finite solution. Its reciprocal is consistent with the [earlier optical inversion](../optics/METHOD.md) only after updating the reference saturation to s × G(q).

## When gains differ

With stable remainder apart from optics, use

```text
r = (1 − w)G_other + w G_local(1 − L)
G_all = (1 − w)G_other + w G_local
w_after = w G_local / G_all.
```

An equivalent expression is G_all(1 − w_after L). Using the initial share instead makes the actual minus approximated ratio equal to w(1 − w)L(G_other − G_local). [challenge.py](challenge.py) checks this identity and the waveform counterexamples. The last two columns of [heterogeneous.csv](heterogeneous.csv) contrast total local loss under these two calculations. Empty offset cells denote no local loss in [0,1] restoring a ratio of one. Peaks and phases can break both formulations.

For a purely hypothetical area fraction b with a uniform upper bound D on the ratio of maximum to minimum baseline response density, the smallest share b/[b + D(1 − b)] places the minimum density in the region and maximum outside. Interchange these to get the largest share Db/[Db + 1 − b]. This argument requires additive signal contributions and an actual full-field area fraction. It is invalid for an arbitrary count of abnormal segments in a selected set of scans.

## Custom parameters

Use `python -B response.py --share 0.25` plus any of these options. The numerical limits guard the implementation and have no experimental interpretation.

| Option | Meaning | Allowed values | Default |
|---|---|---|---|
| `--share` | Regional baseline response share w | 0.000001–1 | Required for a custom run |
| `--loss` | Hypothetical local loss L for the forward range | 0–1 | 1 |
| `--qlo`, `--qhi` | Effective light ratio bounds | 0.01–100, ordered | 1, 1.25 |
| `--s` | Earlier fractional saturation | 0 to less than 1 | 0.5 |
| `--n` | Response exponent | 0.1–10 | 1 |
| `--e` | Fractional multiplicative error per reading | 0–0.9 | 0.05 |
| `--c` | Fractional change bound in the rest | 0–1 | 0 |
| `--r` | Observed amplitude ratio for inverse limits | 0–100 | 1 |
| `--tau` | Global drop criterion | Greater than 0 through 1 | 0.2 |

A zero s denotes the weak-input limit. Only use ratios with a positive, reliable reference. The fixed grid in scenarios.csv uses q_low = 1. Blank force or exact-offset columns mean impossible within the stated bounds or no finite offset, respectively. The offset column assumes unchanged remainder and zero recording errors irrespective of the sensitivity ranges elsewhere in that row. Computations use floating-point arithmetic and a small comparison tolerance near endpoints. Decimal checks use separate direct response calculations and reverse the reference direction.
