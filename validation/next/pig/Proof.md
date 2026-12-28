# Two short checks on the response-curve fits

These are post hoc arithmetic examples using [right-eye DA reports](printed.csv) and the [assumed strength order](PLAN.md). Neither identifies a mechanism. Let **A** denote baseline, **B** later and the numeral the recorded step. Later inputs are multiplied by q in [1/3, 3] and later magnitudes by z = 1/g. The following bounds allow **any** positive g.

For a relative tolerance e about the fitted value, put K = (1+e)/(1−e). A single-peaked curve cannot have a dip below both neighbors. Thus for any three ordered, gain-adjusted observations, including equal inputs, the smaller outer observation must be at most K times the middle one. A nondecreasing curve has the analogous rule for any ordered pair. Steps 5 and 6 have baseline strengths 1 and 3. At least one of B5 and B6 must fall in [1, 3], since their effective strengths are q and 3q.

## B435 — the weakest retained step can matter

On b alone, steps 2–6, B2 is before A3 because 0.03q < 0.1. Apply the no-dip rule to B2, A3, A5. Then apply it between A5 and A6 to whichever of B5 and B6 falls there.

```text
min(125.62 z, 211.70) ≤ K × 29.40
178.71 ≤ K × 278.19 z
```

For K below 211.70/29.40 the first bound constrains z. Eliminating z yields K² ≥ (125.62 × 178.71)/(29.40 × 278.19), also true for larger K. Thus e must reach **24.720314%** (rounded), attained at q = 2. With steps 3–6 alone, the minimum drops to 9.8559%. The [display audit](audit/README.md) puts the step-2 baseline N–a separation right at two coordinate quanta. This example calls for checking the weak-step recording before interpreting a lack of fit.

## B426 — the shared amplitude scale matters

For steps 3–6, the [two-wave check](Extension.md) allows a separate response curve for each wave. Nondecreasing a magnitude requires the later step 5 to fit at or below the baseline step 6, allowing error. For b use the same bracket argument as above. A shared scale must satisfy both

```text
101.77 z ≤ K × 52.43          from a
202.72 ≤ K × 232.48 z         from b
```

At 10%, the first requires z ≤ 0.62967 while the second requires z ≥ 0.71344 (outward rounding). The exact bound K² ≥ (101.77 × 202.72)/(52.43 × 232.48) gives a minimum e of **13.081061%** (rounded), attained at q = 2. Yet at q = 2, gains of 2 for a and 1 for b fit all eight pairs of printed values within 10%. This directly tests the common-gain assumption. It does not show that either actual gain changed. The b distance also uses the a marker, so the two measurements can share errors.

## Independent calculation

Run `python -B -S check.py` and `python -B -S joint_check.py` from this directory. They verify the two examples and compare all 420 reported minima and 2,100 exact decisions against [fits.csv](fits.csv) and [joint.csv](joint.csv). The joint checker counts both curves passing with independent shifts under “split q” as a diagnostic only. The separate, common and fixed cases require one shift.

The checker uses the smallest unimodal sequence above all observations. At each input it is the smaller of the maximum so far and the maximum from there to the end. This bound follows from the no-dip rule and itself rises then falls. For a nondecreasing curve use just the maximum so far. At tied inputs use every observation in both maxima and check every upper limit. Expanding the maximum and minimum gives upper and lower inequalities on z. Their pairwise conflicts give the exact squared threshold K² with rational arithmetic, without a peak search. Full derivation in [check.py](check.py).

Data derived from Czech Academy of Sciences, Institute of Animal Physiology and Genetics, [Full-field electroretinography data](https://doi.org/10.5281/zenodo.15130305), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
