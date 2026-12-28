# Can a change in light delivery alone explain a pair of ERG profiles?

**First test the ordering within each visit.** If an earlier bright reading is smaller than an earlier dim reading by more than a stated tolerance can explain, a rising response model fails on that range before any between-visit interpretation. This is a question about the recorded peaks and the proposed model. A failed check cannot identify damage.

[Analysis plan](../leads/PLAN.md) · [Independent implementation](Checks.md) · [External measurement control](Control.md) · [Original identification problem](../../evidence/Identification.md)

## What is fixed

For an existing pair of recordings of the same eye, use identical positive stimulus strengths in **linear** units, a single adaptation, waveform and amplitude convention, matching instruments and an explicit technical acceptance rule. Increasing strength must be a defensible ordering on the segment being checked. Document rejected recordings separately. No inference is possible for missing, zero or non-recordable peaks with this strictly positive model. The [two-visit report](../../Columns.md) keeps those distinct. Do not turn a clinical grade, transmission flag or image contrast into a light ratio.

Call the matched input strengths s, the earlier measured amplitudes x, and later measured amplitudes y. Assume a single positive nondecreasing response F. The earlier true amplitude is F(s) and the later one is g F(q s). Positive q scales effective retinal input and positive g scales the response. Technical gain and physiological response can both enter g. Neither parameter identifies a retinal location. The same q and g apply to every strength within this comparison. No independence of the two eyes, individual readings or their errors is needed.

A reading is the corresponding true amplitude times (1 + δ), with |δ| ≤ e < 1. For the fixed-vertical-scale test set g = 1. Call this the optical-only explanation as shorthand for a horizontal change within this model. Even that change could reflect altered retinal sensitivity. A compatible profile does not demonstrate a media effect.

## Exact calculation

Write h = (1+e)/(1−e). Each observation z places the unscaled response in [z/(1+e), z/(1−e)] after dividing later observations by g. Any lower endpoint must lie at or below every upper endpoint at an equal or larger effective input. These pairwise conditions suffice. At each ordered input use the running maximum of all lower endpoints, including ties. The resulting response is nondecreasing and lies inside every interval.

* Within each visit let W be the maximum of one and every earlier-in-strength / later-in-strength amplitude ratio. Require W ≤ h.
* Across visits form ratios yⱼ/xᵢ. If q sⱼ ≤ sᵢ they give a lower constraint on g. Take their maximum L, default zero. Ratios with q sⱼ ≥ sᵢ give an upper constraint. Take their minimum U, default infinity. Both apply at equality.
* For that input ordering the allowed scale interval is [L/h, U h] restricted to g > 0. Omit empty intervals. At fixed g the minimum h is max(W, L/g, g/U). Undo the transformation with e = (h−1)/(h+1).

Only q = sᵢ/sⱼ changes an ordering. [The solver](profile_bounds.py) sorts these crossings and computes cumulative extrema from both ends. It tests exact ties and all intervening orders in the allowed q range. It returns the **union** of feasible scale intervals and an example input factor at the minimum fixed-g error. No interpolation grid, fitted response exponent or maximally stimulated amplitude is needed. A crossing-free interval of possible q values gives identical order information throughout.

## Why this differs from fitting a curve

Consider two hypothetical strengths (1, 3) with early peaks (1, 4) and late peaks (2, 6). Allow q between 0.5 and 2 and no measurement error. The admissible g values form [0.5, 1.5] and [2, 6]. Reporting only a minimum and maximum would incorrectly permit g = 1.75. The independent checker exercises this and exact ties. Coarse spacing can also leave a change in q of 0.1% indistinguishable from a twofold change on an unrestricted steep curve.

For a scientific review, state the optical range and error budget **before** testing a candidate profile. Check for failure of the ordering assumption, then check the fixed vertical response, then test other scales. If even the free scale fails, the entire assumed response family, horizontal range or measurement tolerance may be wrong. Never replace missing evidence with a fitted scale. The [ISCEV discussion of dark-adapted stimulus responses](https://pmc.ncbi.nlm.nih.gov/articles/PMC11332362/) describes complications with a single response curve in a different setting. Inspect the waveform and the species-specific response domain before interpreting these conditional calculations.

## Example for Python

Run from this directory with Python 3.11 or later.

```python
from profile_bounds import prepare, witness

s, x, y = [1, 3], [1, 4], [2, 6]
m = prepare(s, x, y, "0.5", 2)
print(m.intervals(0))
e, q = m.requirement(1)
print(e, q, witness(s, x, y, q, 1, e))
```

The project uses exact fractions for the bounds. Prefer integers, rational values or exact decimal strings. A reported finite bound at a given tolerance has no confidence-level interpretation.
