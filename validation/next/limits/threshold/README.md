# How small a peak error can erase a group difference?

Open [Peak.html](../../../../Peak.html) locally. It works without uploading records. This companion to [Waves](../../../../START-WAVES.md) takes the same two-group eye table. Choose it when an independent error at the positive peak could remain after subtracting the shared trough. **Do not use the simulated 3.15 µV as an equipment standard.** The calculator recomputes the boundary for the entered eyes.

## Try three decisions

1. **Week 8.** Start at G = 1.10, a peak limit of 3 µV and a separate trough allowance of 20 µV per date. The peak difference survives every gain assumption. Change only the peak limit to 4. One gain per group, per animal or per eye now allows a two-wave fit. One common gain still fails. A group-specific gain must have an independent technical justification.
2. **Fellow eyes.** Switch between the [paired and reassigned examples](../Example.md). The measurements and their group means are identical. With one gain per animal, the required error changes from 1.761 to 3.946 µV. Only two right-eye assignments differ. Check the original eye key. Do not search real records for a convenient pairing.
3. **Invalid adjustment.** In the last illustration, the signed peaks can already agree. The constructed two-wave adjustment makes one amplitude nonpositive. That construction must be rejected. Another one might work.

## What the inputs mean

Use one archive, two visits, two groups, one flash setting, accepted traces and matched eyes. Check the [original inclusion and weighting assumptions](../Eyes.md). Use anonymous animal codes. The worksheet uses V minus R in the change of group means. Each animal has equal weight within group, divided across its included eyes. The signed peak P = b − a is the peak relative to the pre-flash reference when a is positive trough depth and b runs from the same trough to the b-wave peak.

| Input | Interpretation |
|---|---|
| Gain ceiling G | At follow-up a block of records shares a reciprocal gain h between 1/G and G. At the reference visit h = 1. |
| Peak error E | At each date a separate signed term e on b has magnitude at most E. This error survives when a is subtracted. |
| Trough shift | At each date a signed term u applies to both a and b, before applying h. The limit is per date. In Waves the trough term is **net** across visits. Never transfer limits between the two formulations without accounting for baseline. |

The two adjusted values at a date are h(a−u) and h(b−u−e). A different reference can change both measured magnitudes. The separate error here acts on b alone. A scale factor is not a measurement of optical transmission. The selected trial set can also matter, as shown in [one independent exam](../third/peakmarks/README.md).

## How to read the table

* **Peak gap remains** means no permissible adjustment can equalize peak changes under the entered gain and peak limits, even if trough shift is unrestricted.
* **Peak possible** means the peak equation can be met. The example needs a larger shift or has a nonpositive adjusted a or b. Agreement in both waves is unresolved.
* **Both waves fit** means one construction satisfies both wave equations, the three limits and positive a and b. Signed peaks can be negative. A fit cannot establish that measurement error occurred or that the corrected values are true.

Only the minimum peak error is optimized. The example shift is sufficient at the selected gains when the amplitude checks pass. When several peak-optimal gains exist, other choices can require less shift. Comparisons use exact fractions before rounding for display. Each run evaluates one reference and one follow-up. The [two-visit construction across weeks 8 and 12](../third/Peak.md) uses separate code to preserve one baseline error across both follow-ups. The weekly worksheet can therefore return a different sufficient shift.

## Calculation

Write w for the signed eye weight, positive in V and negative in R. Define

```
N(h) = Σ w (h P₁ − P₀)
B(h) = Σ |w| (1 + h)
E*   = min |N(h)| / B(h).
```

At fixed h, the largest attainable reduction in the signed difference at allowance E is E × B(h). Choose opposite error signs between groups and between dates. If zero lies between the smallest and largest N, interpolate their gain vectors and set E* = 0. Otherwise let s be the fixed sign of N. Write c for a gain block's sum of wP₁ and m for its sum of |w|. At the minimum ratio r, minimizing sN − rB sets that block's h to its upper endpoint when sc/m is below r, and to its lower endpoint when above. Ties are free. Sort by sc/m and scan the prefixes. This checks at most one more candidate than the number of blocks.

For those gains the example trough allowance is |Σ w(h a₁ − a₀)| / B(h). Assign opposite trough terms to the two dates and the two groups. [The solver](threshold.js) checks both adjusted mean changes exactly and flags every construction with nonpositive a or b. The [independent solver](oracle/README.md) checks all endpoints and possible zero crossings on 34 small tables.

## Data and verification

The [week-8 illustration](illustration.csv) uses [the constructed changes](../third/Peak.md) and [the recorded paired controls](../third/Paired.md). The follow-up values, eye links, group labels and side assignments are hypothetical. Amplitudes are rounded to six decimal places for entry. This precision is for replay. Derived records adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) through selection, centering, reassignment and simulation using summaries from [Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312).

Use `python -B -S build.py` to reproduce the example and check the worksheet in memory. Add `--write` only to regenerate the two files. [The layout test](browser.cjs) uses local Playwright with Chromium, optionally set via OCT_CHROME. The [supplementary replay](../additional.py) also checks the independent calculations. No animal identifiers are necessary. Keep local reports and small counts private.
