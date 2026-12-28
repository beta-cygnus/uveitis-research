# A stronger flash can coincide with a smaller recorded b-wave

**Retain the strength series, the trace reference and the same eye.** In three of eleven right eyes with resolvable marker directions on dark steps 3–6, the b-wave fell at least 20% from step 4 to the stronger step 5 in the very same later session. The three reductions were about 21%, 22% and 23%. More effective light cannot automatically be treated as an increase in this endpoint over every measured range.

[Study and source checks](Source.md) · [Report geometry](audit/README.md) · [Analysis plan](PLAN.md) · [Input substitution](Starts.md) · [Model proof](Proof.md) · [Reference sensitivity](reference/README.md) · [Continuous shift limits](smooth/README.md) · [Shared gain by date](session/README.md)

## What happened in the same eye?

The [Király et al. archive](https://doi.org/10.5281/zenodo.15130305) has 12 right eyes with an earlier and a later report 53–54 days apart. These are three of the 12 with same-side [terminal tissue grades](histology.csv) in the [surgical study](https://doi.org/10.1167/iovs.66.1.48). The table uses changes in the instrument's printed b column relative to the earlier value. The light-adapted series uses distinct measurements. Neither a common physiology nor shared thresholds across those columns should be assumed.

| Right eye | Terminal retinal atrophy / inflammatory cells | Dark step 1 | Dark step 6 | Light single | Light 30 Hz |
|---|---|---:|---:|---:|---:|
| B416 | 2 / 2 | −62.4% | +40.5% | +30.7% | +1.5% |
| B417 | 0 / 0 | −1.7% | +36.1% | +33.5% | +34.1% |
| B426 | 0 / 0 | −58.9% | +4.5% | −28.4% | −20.6% |

**B416 is the informative example.** Its dark b-wave went from 57.45 to 21.58 µV at step 1 and from 153.29 to 215.44 µV at step 6. Every other dark step rose. B426 has a similarly large fall at the weakest step with different terminal findings. The weak step has a small reference-to-a separation in both comparisons. We cannot date the tissue changes, infer lesion-specific function from full-field recordings, or estimate accuracy from these three selected eyes. Six further animals have tissue scores on the opposite side only. Three lack a tissue row. No unexamined eye is counted as negative.

Among all 12 right eyes, eight have both a rise and a fall across dark strengths. Four have at least one 20% rise and one 20% fall. Withholding the two profiles with a clear orientation or timing flag leaves seven and four of ten respectively. Requiring both marker directions to be resolved throughout would leave **zero** six-step profiles. On the four stronger steps alone the latter rule retains 11 eyes, five with mixed directions and just one with changes of at least 20% in both directions. [Rows](changes.csv) · [Animal counts](animal.csv)

**Provenance limit.** The exported measurements do not fully reproduce the published Figure 5. Folder, table and display checks do not tell us what the investigators accepted, remeasured or excluded. The [source note](Source.md) tests alternatives and the [trace audit](audit/README.md) separates absolute marker distance from polarity and technical validity. This analysis concerns the public report values.

## Simulating a different input

Keep the earlier recording and deliberately substitute the **observed** next higher or lower dark step from the same eye's second session. This represents an index change with real observations. It does not recreate opacity, prove the actual flash order or estimate effective retinal light. The publication lists strengths 0.01, 0.03, 0.1, 0.3, 1 and 3. Mapping them in order to report steps is an assumption. Adjacent steps alternate between factors of 3 and 10/3.

* On steps 3–6 with the same 11 eyes and the same two eligible starting steps, 3 of 22 matched comparisons meet the 20% fall rule. Substituting one step lower gives 6 of 22, and one step higher also gives 6 of 22. Those six occur in six and four eyes respectively. Repeated comparisons do not make 22 animals.
* In a fixed set of nine eyes, allowing start 3 as well as starts 4 and 5 changes the lower-versus-higher counts from 5 versus 6 to 14 versus 6. **The apparent direction depends on where the comparison starts.** See [common opportunities](Starts.md). The [complete substitution table](shifted.csv) and [all-start summaries](screens.csv) include directional edge steps. A new flag at a strength need not mean a newly flagged eye.

## Can one response curve fit both sessions?

Test whether a shared, nonnegative response f could give first-session values f(x) and later values g f(qx), where q is a change of effective input and g is a common vertical gain within this eye. Allow b to rise and then fall at most once, including flat segments. The measurement may deviate by up to e of its fitted value. We first varied q from one third to three, including one, and estimated the **minimum tolerance** needed for any fit. All ratios and error bounds here are hypothetical.

| Dark steps | Right eyes | At ±10%, fit with q alone | At ±10%, fit with q and a gain |
|---|---:|---:|---:|
| 1–6, printed | 12 | 4 | 7 |
| 1–6, withholding clear timing or orientation problems | 10 | 4 | 7 |
| 2–6, both directions resolved | 9 | 5 | 9 |
| 3–6, both directions resolved | 11 | 6 | 11 |

For B416 an effective input ratio of 2/3 and gain of about 1.281 allow an exact single-peaked fit to all six dark b-wave observations per session. The [construction](examples.csv) supplies **one witness**. The order test alone cannot tell a large shift from a tiny one in the same open interval. Exact equality of inputs instead forces the same underlying value. [All fits](fits.csv) · [Calculation](Method.md)

### Does a second wave help?

A [post hoc test](Extension.md) uses only steps 3–6 in the 11 eyes with resolved marker directions and ordered peaks. Require a nondecreasing a-wave magnitude, a single-peaked b-wave and a common q, with both measured amplitudes within 10% of their fitted values. Five eyes fit without a gain change, nine with **one gain shared across both waves** and all 11 with distinct gains by wave. B416 fits the shared-gain model exactly, even with its terminal findings. A good fit cannot rule out retinal pathology.

B426 and B435 fail the common-gain model at 10%, needing at least 13.08% and 12.71% respectively. But moving the a reference to the first visible trace sample as a [sensitivity check](reference/README.md) makes B426 compatible at 10%. That reference has no claim to physiological superiority. B435 also has a timing issue at the weaker step 1, outside this four-step test. [Two-wave results](joint.csv)

**Decision for a lab.** If a claim depends on a change at a single strength, check a second strength on the same accepted recordings, recheck the reference and compare both waves where defined. Keep elapsed time, transmission or field evidence and separate injury grades. This surgical cohort provides a check of measurement explanations, without a direct test of [noninfectious uveitis](../../PLAN.md).
