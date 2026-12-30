# Does the starting waveform change the answer?

**Yes. Preserve the absolute a and b values at the original flash setting.** In the [Shayan comparison](Contrast.md), we have printed group b changes and chart estimates of a changes. We do not know their initial amplitudes. We asked how often a single recording explanation would remain possible across **all 6,070,680 ordered assignments** of two five-mouse groups from four wild-type control panels from one separate study.

At the brighter of two control levels, no assignment admitted both changes with a net shared shift of at most 20 µV per group and gains from 1/1.15 to 1.15. At the next lower level, **222,350** did at nominal positions. Allowing ±4 pixels raised that count to **1,224,924**. These are the same control mice at different levels. Control choice and chart precision can change which explanations are excluded.

**Sensitivity to averaging.** This exclusion assumes one gain per group. In the [individual-gain extension](mixing/README.md) the same brighter control family admits constructed fits under 20 µV once different mice can have different gains. Those constructions match the means only. Keep the original eye profiles and technical records.

## Separate versus shared explanations

Here G = 1.15. The table uses the first chart reading, printed b changes at weeks 8 and 12 and a fixed assignment across dates. Each entry counts assignments that fit **both weeks**. Separate tests allow each signal to choose its own gain and chart coordinates with no additive shift. The joint test requires a single gain for both waves in each group on each date. One signed change of trough moves both wave amplitudes together. U is the largest allowed absolute net term on the follow-up scale.

| Control level, log cd·s/m² | Allowed pixels | a and b separately | a, b and peak separately | Joint U=15 µV | Joint U=20 µV | Joint U=40 µV |
|---|---:|---:|---:|---:|---:|---:|
| +0.3 | 0 | 6,070,680 | 408,885 | 0 | 0 | 408,885 |
| +0.3 | 4 | 6,070,680 | 1,457,384 | 0 | 0 | 1,457,384 |
| −0.7 | 0 | 3,850,046 | 222,350 | 6,508 | 222,350 | 222,350 |
| −0.7 | 4 | 3,863,183 | 1,224,924 | 1,224,924 | 1,224,924 | 1,224,924 |

**These counts do not estimate probabilities.** The sets repeatedly use the same 60 mice. Neither control level equals the 24.1 cd·s/m² reported by Shayan. They supply starting voltages for a stress test. Do not interpret them as transfer standards for a disease cohort, retinal visibility estimates or instrument measurements. The [primary plan](PopulationPlan.md) concerned +0.3. We added −0.7 after inspecting those results because all 60 controls have complete bilateral measurements there too. At −1.7 four mice lack complete pairs and some assigned starts would yield nonpositive final a magnitudes. We did not extrapolate the positive-amplitude calculation to that setting.

### What survives the checks?

* **Independent proof.** The [exact support bound](popreview/README.md) rules out U≤20 at +0.3 through G=1.20, including both readings and ±4 pixels. It uses a weighted combination of the two waves to test every possible split. Exact integer enumeration checks the key G=1.15 counts separately.
* **Second reading.** At G=1.15, U=20 and ±4 pixels, the second reading gives zero and 1,203,585 fits at +0.3 and −0.7. The nominal −0.7 result is 216,071. These are alternative readings of one figure.
* **One counterexample outside both control panels.** Equal initial means a=52, b=347 µV admit a [constructed zero-offset fit](popreview/README.md) at G=1.20 within ±4 pixels. Its a-wave mean is below the range of these control assignments. A conclusion about what the actual cohort rules out requires its starting measurements.
* **Which uncertainty matters?** A signed peak can be hidden by a positive average. A [constructed example](sign/README.md) reverses the sign of a bound when gain can vary by mouse. An [electrode-position comparison](sign/Position.md) also cautions against assuming that both waves always scale together. Changing the gain across visits has [separate implications](drift/README.md).
* **Lab priority.** Retrieve original a and b, matched strengths and session assignments. Confirm that an apparent trough shift is compatible with the [underlying waveform](pig/README.md). The equal-change explanation here still permits biological change in both arms.

## Audit trail

For every panel choose two disjoint sets of five. Use within-mouse averages from the [Liber control archive](scales/README.md). For each wave and gain pair form the interval of allowed normalized errors as in the [single split derivation](Joint.md). At nominal readings, the peak equality gives a segment of feasible reciprocal gains. Search its endpoints and any zero crossing. For uncertainty, clip each gain polygon to where the a and b intervals intersect. The least absolute shift is the distance of the attainable interval from zero. Along polygon edges check both vertices and crossings between the two lower or the two upper bounds. Reuse membership across weeks, take the larger of the two minimum net terms and count each allocation only once. The calculation checks the area of allowed readings, without imposing the additional restrictions from individual assignments of eyes or SEM caps.

[Brighter totals](pooled.csv) · [Panel rows](population.csv) · [Minimum examples](examples.csv) · [Adjacent totals](pooled_lower.csv) · [Panel rows](population_lower.csv) · [Minimum examples](examples_lower.csv) · [Faster replay](Batch.md)

The full scan uses floating-point arithmetic. Rational checks cover selected splits, minima and threshold neighbors. The separate [integer tests](popreview/count.py) address the main claims. The remaining grid counts are numerical results. For the 144 primary rows use `python -B -S fast.py` with Node available. For the detailed checks use `python -B -S population.py` and repeat with `--lower`. Each program checks output against saved values. Use `--workers 1` to run serially.

Derived control examples and counts adapt [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include paired group selection and imposed changes. No original control was linked to another study.
