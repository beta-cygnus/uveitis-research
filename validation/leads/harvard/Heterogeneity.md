# Could different input shifts explain the two waves together?

**Yes, as a mathematical possibility.** One shared input factor cannot reproduce the nominal means in [Figure 7A](https://doi.org/10.1371/journal.pone.0227524.g007). Allowing each unit its own factor, shared across both waves, can reproduce all 12 means and all 12 sample SDs exactly. The explanation requires large shifts under this model. It does not show that the shifts occurred.

The distinguishing archive question is whether independent information can limit *each unit's* effective input change. A common group estimate cannot supply that constraint. For example, if every unit retained at least 10% of its earlier input, this explanation would fail even with the graphical tolerance below. That would still leave other explanations, including incompatible recording conditions.

## What was held fixed

Take the PBS dark-adapted amplitude magnitudes at −20, −10 and 0 dB as responses to relative inputs 1, 10 and 100. Within each panel use [pixel heights and SD lengths](Reading.md) with one common zero and scale. The two panels need not have the same vertical scale.

| Wave | Visit | Mean heights | Sample SD lengths |
|---|---|---|---|
| a | Earlier | 97.5, 199.5, 281.5 | 44, 63, 67 |
| a | Later | 61.5, 109.5, 202.5 | 26, 45, 57 |
| b | Earlier | 193, 250, 372 | 32, 61, 57 |
| b | Later | 142, 155, 206 | 38, 35, 35 |

Assume eight equally weighted complete units throughout. Within each unit each wave has its own unchanged, positive nondecreasing curve. At the later visit its three inputs are multiplied by q > 0. Use one q for both waves in that unit, no vertical scaling and zero amplitude error. Curves may differ across units. The figure supplies marginal summaries. It cannot verify a paired roster, eye side, within-unit covariance or trace quality. The [source audit](../../../ledger/Harvard.md) also flags conflicting visit times. A unit here is a mathematical index.

## Minimum count with q < 0.1

| Allowed factors | Nominal minimum | Minimum allowing ±3 pixels | Example at nominal heights |
|---|---:|---:|---|
| Any positive q | 3 of 8 | 2 of 8 | One at 0.005, two at 0.05, five at 0.5 |
| All q ≥ 0.01 | 4 of 8 | 3 of 8 | Four at 0.05, four at 0.5 |

Both bounds are attainable even with an upper log-slope of 1. Thus three extreme shifts suffice at nominal heights, but at that count **at least one unit must have q < 0.01**. The examples use losses in all units. They establish minima for crossing the stated thresholds only.

The ±3-pixel column minimizes across possible chart readings. Allow independent changes to each bar and cap row and a shared zero per wave. These are sensitivity scenarios, with no probability assigned. A one-pixel change already defeats the unrestricted nominal minimum.

## Proof of necessity

Number the three strengths 0, 1, 2. Write X and Y for earlier and later values. A shared q would require q > 0.1 from wave a because mean Y₁ exceeds mean X₀ (109.5 versus 97.5). Wave b requires q < 0.1 (155 versus 193). Equality would force matching responses at those inputs. The signs survive the ±3-pixel check.

Use wave b for the count bounds. Let k units have q < 0.1 and let H be the remaining h = 8 − k. For any eight values with mean m and sample SD s, their sum on H is at least h m − s R, where R = √(7 k h / 8). This follows by centering the indicator of H, whose squared norm is k h / 8, and applying Cauchy–Schwarz. The SD of a difference is at most the sum of the SDs.

1. On H, X₀ ≤ Y₁. For X₀ − Y₁ the mean is 38 and the SD is at most 67. Thus 38 h ≤ 67 R. Even k = 2 fails, since 228 > 67 √(10.5). Smaller k also fail.
2. If q ≥ 0.01 everywhere then Y₂ ≥ X₀ everywhere. On H, Y₂ ≥ X₁ and Y₁ ≥ X₀. Consequently the sum of Y₂ − X₀ across all units is at least the sum of X₁ − Y₁ on H. Thus 104 ≥ 95 h − 96 R. At k = 3 the right side exceeds 127. This rules out three under the extra restriction.

For ±3 pixels, each mean difference can move by at most 6 because the common zero cancels. Each SD can move by at most 6. Conservative necessary inequalities become 32 h ≤ 79 R and, with the extra restriction, 152 ≥ 89 h − 108 R. They exclude k below 2 and 3 respectively. The [checker](hetero.py) evaluates both inequalities for every k by exact squaring.

## Proof of attainability

Run `python -B -S validation/leads/harvard/hetero.py`. Add `--show` to see rounded **invented** profiles. Each letter in the code represents the factor for one unit in both waves. The letters e, d and u denote 0.005, 0.05 and 0.5 respectively.

The first two constructions use the nominal readings. For the other two only wave b moves. Each pair below gives the bar and cap row offsets in pixels, positive downward. The shared zero stays fixed.

* **Two below 0.1.** Move X₀ by (+1,−1) and Y₁ by (−1,−1). Their mean and SD become (192,34) and (156,35). Use two factors of 0.005 and six of 0.5.
* **Three below 0.1 with none below 0.01.** Move X₀ by (+2,+2), X₁ by (+2,−2), Y₁ by (−2,−2) and Y₂ by (−2,+2). Use three factors of 0.05 and five of 0.5.

Each of the twelve columns uses an eight-entry integer vector v chosen by numerical search. Define dᵢ = 8vᵢ − Σv. The exact synthetic values are m + dᵢ √(7s² / Σd²). They have mean m and sample SD s by construction. The integer vectors store directions only. They contain no original rows.

For each unit and wave, sort the six effective inputs. The script encloses every square root between rational numbers using integer square roots. At adjacent inputs u < v it certifies 1 < F(v)/F(u) < v/u. Linear interpolation in log response versus log input then provides a continuous curve through every knot. The smallest integer upper log-slope for each construction is **1**, since zero would require a constant response. Floating-point logs are for display only. This [slope restriction](../../profiles/Slope.md) is hypothetical. The construction constrains each wave separately and imposes no waveform model.

Numerical readings adapted from [Ahmed et al., PLOS ONE, Figure 7](https://doi.org/10.1371/journal.pone.0227524.g007), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These are conditional calculations on an aggregate figure. They establish neither an individual change nor outside confirmation of a structural or functional finding.
