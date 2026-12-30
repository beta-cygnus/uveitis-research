# Can averaging create an apparent trough shift?

**Yes.** All four fictional eyes follow pure gain changes. No extra trough marking shift was added. Yet fitting one gain per group needs at least **4 µV per group** at the first strength. Before using a minimum to prioritize waveform review, check whether each group could reasonably have one gain.

## Try the same records two ways

Each mouse contributes one eye at two strengths and two visits. The [matched](matched.csv) and [crossed](crossed.csv) files differ only in which group B mouse gets which complete follow-up profile. They are two versions of one invented example.

1. Load each file separately in **Your archive** in [Calibration](../../../../Calibration.html). Set the percentage allowance and offset to zero. All four matched eyes fit gain alone. In the crossed file two fit, and two cannot fit even with unlimited shifts. This test uses one **uncapped gain per eye** across strengths. It asks whether the underlying response could have stayed unchanged.
2. Enter the following means in [Waves](../../../../Waves.html). Set G to 1.10 and the net limit to zero. Use each strength separately. **Both files give identical inputs.** This test allows a common biological change across groups and assumes one gain within each group.

| Strength | Group A, first → later (a, b) | Group B, first → later (a, b) | Minimum net limit, separate gains | One gain for both groups |
|---|---|---|---:|---:|
| 1 | (200, 400) → (200, 400) | (200, 400) → (192, 392) | 4 µV | 4 µV |
| 2 | (250, 550) → (250, 550) | (250, 550) → (242, 538) | 350/149 µV | No fit |

In the matched file group A stays fixed. Group B gains are 1.08 and 0.92 at both strengths. At strength 1, (100, 300) becomes (108, 324) and (300, 500) becomes (276, 460). Both group mean peaks b − a stay at 200. Equal corrected peak changes therefore force equal group gains. The two group offsets must differ by 8 µV, so the smallest symmetric limit is 4. Opposite offsets of 4 at gain 1 achieve it.

## What an archive can bound

Assume pure individual gain, unchanged biological responses, no additive shift, positive starting a magnitudes and peaks P = b − a, and the same normalized weights wᵢ across waves and visits. Write A₀ and P₀ for group starting means and A₁ and P₁ for later means. Compute the following from the original starting records locally.

`xᵢ = wᵢ aᵢ / A₀, yᵢ = wᵢ Pᵢ / P₀, D = ½ Σ |xᵢ − yᵢ|`

Then **|A₁/A₀ − P₁/P₀| ≤ D × (maximum gain − minimum gain)**. The ratio difference is Σ (xᵢ − yᵢ) gᵢ. Both sets of shares sum to one, so subtracting the midpoint gain from each gᵢ leaves the sum unchanged. The triangle inequality gives the bound. Assigning the larger gain to all positive differences and the smaller gain to negative ones attains equality for that strength.

Group B at strength 1 has x = (¼, ¾), y = (½, ½) and D = ¼. Its difference of 0.04 requires a spread of at least 0.16, exactly attained here. If D is zero, the two ratios must match. Passing this necessary test cannot establish a simultaneous fit across strengths. Failing it excludes only this narrow pure-gain model. Printed means alone cannot supply the shares.

## Decision for a historical report

* **Proceed with a sensitivity check** if one original sentence could change, the same accepted traces and fixed weights are documented, and both groups have absolute means at both visits. Preserve that sentence and the competing explanations. If technical limits or within-group gain consistency lack independent support, keep the results hypothetical.
* **Stop attribution** if the conclusion depends on aggregation or unverifiable linkage. A change of profile assignment can invalidate an eye-level inference while preserving every group mean. Never pair records by amplitude.
* **Separate the evidence.** The [SameEye review](../../pilot/README.md) concerns OCT orientations. The [two-visit review](../../../../Review-plan.md) requires a roster, original component grades, comparable fields and one selected ERG endpoint for a functional comparison. Neither accepts these wave files as proof of inflammation, structural injury or visibility. Keep any source crosswalk on site. Reusing the same recordings in two calculators tests assumptions once on one cohort. Independent biological validation remains open.

[Reproduce the example](check.py) with Python and Node from a full project copy.
