# Can a moving trough explain both dark-adapted ERG changes?

**A moving trough alone cannot account for the two plotted changes under the shared-trace assumptions.** In one display, the b-wave peak relative to the signal baseline must have fallen in at least eight of ten eyes and risen in at least one. At least four of the five bilateral averages must have fallen. No particular eye is identified.

This is an exploratory check of [Shayan et al., Figure 4B](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp). It tests a possible measurement explanation for changes in electrical signal. It cannot date retinal injury or establish the reason for a change.

## What cancels

Let Z be the baseline voltage **within a trace**, T the a-wave trough and P the b-wave peak. The [author manuscript, P14 and P41](https://pmc-oa-opendata.s3.amazonaws.com/PMC13842756.1/PMC13842756.1.xml) supports taking a as a positive magnitude Z − T, and b as P − T at the same dark-adapted strength. Subtraction removes the shared trough. For changes since **week 0**, the residual is

`R = Δb − Δa = Δ(P − Z)`.

This requires a shared trough within each date, or identical trace sets and averaging weights, and the same eye at reference and follow-up. The publication cannot verify those links. If a is instead reported as T − Z, use Δb + Δa. The peak relative to baseline is not the conventional b-wave amplitude.

## What survives arbitrary eye matching

The table assumes ten eyes from five mice per display, one dot per eye per wave, a common roster and ±2 source pixels on each dot and axis anchor. Counts are **separate lower limits** across all correspondences, using the magnitude convention. The two coordinate readings give the same entries. The final column bounds the largest absolute change that must occur in at least one eye, rounded down to whole µV.

| Display | Week | R below zero, eyes | R above zero, eyes | Negative mouse means | Largest absolute R at least |
|---|---:|---:|---:|---:|---:|
| Reg-2.3 | 8 | 8 | 1 | 4 | 148 µV |
| Reg-2.3 | 10 | 3 | 0 | 1 | 123 µV |
| Reg-2.3 | 12 | 5 | 1 | 2 | 111 µV |
| Vit D-15 | 8 | 3 | 2 | 0 | 83 µV |
| Vit D-15 | 10 | 3 | 3 | 0 | 96 µV |
| Vit D-15 | 12 | 1 | 3 | 0 | 48 µV |

With stable identities across weeks 8 and 12 in Reg-2.3, at least three eyes and one bilateral mouse average have negative R at both visits. They need not be the same subset. At ±4 pixels the eye floor falls to two and the mouse counts alone no longer force overlap.

## Can one gain explain the differences?

This additional stress test was chosen after reading the panels.

* At week 10 in Vit D-15, even at ±4 pixels, six a-wave magnitudes fall and six b-wave amplitudes rise with certainty in the chart model. At least two eyes therefore have **opposite changes**. Positive reference amplitudes multiplied by one factor per eye could not do that. An extra 4.9 µV of uncertainty on each plotted change still forces two. At 5 µV there is an assignment with no opposed signs. These scenarios do not estimate recording error.
* At that same visit, under **either a-wave sign convention**, at least two R values are positive and at least two negative at ±4 pixels. If every reference P − Z is positive, even adding arbitrary shared-trough offsets to one common gain across all eyes cannot explain those mixed signs. The condition on reference peaks cannot be checked from these dots.
* Allow **both** gain and trough offset to vary by eye and visit, and any finite set of changes can fit with unrestricted positive starting amplitudes. For changes x and y in the two magnitudes, choose A₀ large enough to keep A positive, then B₀ − A₀ greater than every |y−x|. At each visit take `g=1+(y−x)/(B₀−A₀)` and `u=x−(g−1)A₀`. Applying `gA₀+u` and `gB₀+u` recovers both values exactly. This is a mathematical counterexample with no calibration claim.

## What would change an archive review?

Check whether the same traces, polarity, voltage reference and averaging weights underlie both waves. If so, inspect P − Z alongside b before attributing the entire change to a trough. Absolute values, exposure and quality flags still matter. With incompatible traces, stop this subtraction.

The [source search and arithmetic checks](Methods.md) found no additional linked table. [Q1–Q3](../../PLAN.md) remain open. The anonymous changes lack keyed repeated injury and inflammation measures, assessed field visibility and accepted absolute ERGs. Neither representative traces nor the [separate thickness display](../../../thickness/README.md) supply those links.
