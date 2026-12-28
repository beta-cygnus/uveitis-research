# A modest change in the model removes the direction of the input estimate

**The same B416 right-eye recordings admit dimmer, unchanged and brighter effective input.** At 10% independent allowance on each recorded magnitude, a gain in [1/1.10, 1.10] and slope limit K=1, the [earlier model](../../pig/smooth/Exact.md) required q below one. Allow the two amplitudes at each strength to share a net trough shift of at most 84151/9900 µV (about 8.50 µV). The compatible input ratio now ranges continuously from **0.388 to 2.614**. Each ratio can use different fitted curves and offsets. This is an identification problem, not an estimate of the light that entered this eye.

| Log-slope limit K | Offset fixed at zero | Offset bound 84151/9900 µV |
|---|---:|---:|
| 0.5 | 0.633–0.915 | 0.451–2.050 |
| 1 | 0.459–0.957 | 0.388–2.614 |

Intervals round to three decimals. The old and new models restrict q to [1/3,3]. The [old intervals](../../pig/smooth/ranges.csv) and new ones use the same four printed pairs of positive amplitudes at both visits. A change in q represents a horizontal change in the response model. Neither a fundus clarity score nor image gradability measures this stimulus ratio.

## A useful boundary

* For any **unchanged or brighter** fit at these limits, the offset at the last step must reach at least 84151/9900 µV and exceed the first retained step's offset by at least 12532/2475 µV (about 5.06 µV). The first bound is attained throughout the compatible brighter interval. The second is attained at unchanged input. A single shared offset across all strengths fails. Adding a constant to an entire trace changes neither distance.
* An independent tighter bound on the offset or its variation could exclude all those q≥1 fits. If measured gain could instead reach 1.15, unchanged effective input already fits with no offset. The [gain calculation](NoShift.md) gives the exact trade-off at q=1.
* The [11-eye check](Unchanged.md) shows that permitting 10 µV instead of zero increases unchanged-input fits from two to five at K=1, gain cap 1.10 and 10% per-value allowance. The larger counts in the [unrestricted-gain comparison](../observed/README.md) use different assumptions.

B416 OD is the only one of three [right eyes with linked tissue scores](../../pig/Source.md) with both recorded atrophy and inflammatory cells at endpoint. The source is an ocular safety study outside uveitis. The terminal grades cannot show progression. The four steps passed the [marker direction and timing screen](../../pig/audit/README.md). Actual flash input, trace quality and the size of any recording shifts are unknown. Use the printed reference for the intervals above. Never count the same source of error in both the independent allowance and the shared shift.

## Model and lower limit for all q ≥ 1

Use the [study assumptions](Scope.md) and denote steps 3–6 by their numbers. Let the nominal strengths be 0.1, 0.3, 1, 3. Positive underlying curves A and B are evaluated at each strength and later at q times that strength. Later fitted amplitudes are g times these values plus the same signed uᵢ for both waves at step i. A is nondecreasing. B can rise and then fall once. The maximum ratio on a segment is the input ratio to power K, before applying shifts. For an observed magnitude m, the allowed fitted interval is [m/1.10,m/0.90]. Use G=1.10 for the gain cap, L=0.90 and U=84151/9900 µV.

The earlier b value at 0.3 must exceed the one at 1 even after widening. Thus B cannot increase beyond 1. For q≥1,

```
u₆ ≥ 215.44/G − g · 153.29/L ≥ U
u₃ ≤  25.35/L − g ·  24.73/G
```

The first follows from the b curve, the second from a. Subtracting the limits and using g≤G gives the spread bound. These necessary conditions hold even if larger shifts are allowed.

## Sharp upper endpoint for brighter input

At step 4 set R=(0.3q)^K and S=(q/3)^K. Define

```
E = (289.11/G − 45.81/L)/G
A₅ = 68.20/G
B₅ = 170.31/L
```

The trough cancels in b−a. Therefore B(0.3q)−A(0.3q) must reach E. The slope limit between 0.3q and 1 makes this difference at most B₅/R−A₅R. It follows that **A₅R² + ER − B₅ ≤ 0**, independent of U. Let R* be its positive root. The largest possible q is at most (R*)^(1/K)/0.3.

Here is a construction attaining every q from 1 to that endpoint. Use g=G. In each tuple the positions represent steps 3–6. The first two rows are underlying values at the nominal strengths. The next two are underlying values at the shifted strengths, before gain and offset. All values below are in µV.

```
A  = (24.73/G, 41.99/G, A₅, 90.81/G)
B  = (180, 240, B₅, 153.29/L)
A′ = (max(A₃,S A₄), max(A₄,R A₅), max(A₅,S A₆), A₆)
B′ = (max(180,240 S), max(240,E+R A₅), B₅, B₆)
u  = (min(0,25.35/L−G A′₃), min(0,45.81/L−G A′₄), 0.1, U)
```

Interleave each original knot with the shifted one after it. Equal input requires equal values. For A the maxima keep both neighboring slope constraints because the nominal curve already satisfies them. For B the peak is at shifted step 4. On the rise, E + A₅√0.3 ≤ 240 and q^K ≥ 1 bound the increase. On the fall, R·240 ≤ B₅ and the quadratic bound give R B′₄ ≤ B₅. Also S B₅ ≤ B₆. Log-linear interpolation supplies the intermediate response. [The exact check](brighter.py) brackets the root, verifies these inequalities, and checks the output intervals and offsets at every piecewise-linear breakpoint over the enlarged ranges 0≤R≤0.784271 and 0≤S≤0.784271×10/9. This covers both K values without sampling the continuum.

## Sharp lower endpoint for dimmer input

For 1/3≤q≤1, shifted step 4 lies at or above 0.1. Even the highest allowed earlier b at 0.1, largest gain and largest positive shift must support the later b at step 4. Therefore

```
D = ((289.11/G−U)/G)/(178.97/L) = 2517839/2165537
(3q)^K ≥ D
```

The endpoint D^(1/K)/3 is attained. Set v=q^K, S=(3q)^K and T=(q/0.3)^K. Let Lᵢ be each earlier printed a divided by G. Let Hᵢ be (later printed a divided by G, minus U) divided by G. Use g=G and this construction from the endpoint through q=1.

```
A  = (24.73/L, max(L₄,H₅/T), 64, L₆)
A′ = (A₃, max(H₄,v L₄), max(H₅,64 v), max(H₆,v L₆))
B  = B′ = (178.97/L, (289.11/G−U)/G, 170.31/L, 153.29/L)
u  = (−3, U, U, U)
```

Each shifted knot now precedes its original. The gaps from an original knot to the next shifted one permit ratios S, T and S. For B, S≥D and T≥D√(10/9) suffice for all three gaps. For A, v Aᵢ≤A′ᵢ≤Aᵢ holds at all steps. In particular v H₅/T = 0.3^K H₅ ≤ H₄. The first gap follows from H₄≤D A₃ and L₄≤√3 A₃. The middle follows from T A₄≥H₅ and L₄≥√0.3 × 64. The last follows from H₆≤D × 64 and L₆≤√3 × 64. [The dimmer check](dimmer.py) verifies the rational constants and the full amplitude bounds. The two constructions meet at q=1 in their **set of admitted input ratios**. They need not use identical latent amplitudes there.

## Reproduce and interpret

Run `python -B -S brighter.py`, `python -B -S dimmer.py`, `python -B -S fixed.py` and `python -B -S unchanged.py`. The [independent check](Optional.md) uses a separate linear program at unchanged input and checks ten selected input ratios across all eight possible peak locations. The central result is conditional on the particular reference, shape constraints and tolerances. It cannot choose among recording, retinal, pupil, light delivery or media explanations.

Computed from the Czech Academy of Sciences, Institute of Animal Physiology and Genetics, [Full-field electroretinography data](https://doi.org/10.5281/zenodo.15130305), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [associated study](https://doi.org/10.1167/iovs.66.1.48).
