# Could one recording gain explain both waves?

Exploratory protocol dated 28 December 2026 UTC. It extends L11, the assessment of what evidence can settle a review. The [earlier single-wave comparisons](../Control.md), the [known within-block direction comparison](../direction/README.md) and [published summaries](../../leads/harvard/README.md) have already been examined. The new test concerns compatibility across blocks using two waves. No observations are reserved for independent disease validation.

## Fixed question

For the same eye, allow a different positive nondecreasing response function for each wave, the same function for that wave at both dates. Share one positive input factor q. Can a single vertical gain g applied to both later waves explain both sets of readings? Compare the same q with separate gains and with both gains fixed at one. Individual amplitudes can vary by at most e relative to their true values. Every interpretation depends on the specific branch of the response curve, matching and trace quality.

Classify by first failure. Separate unusable peaks before fitting. Check within-visit ordering, whether each wave can fit individually, whether they have a common q, then whether a common gain suffices, then whether gain one works. Preserve possible disconnected scale intervals. If compatible with separate gains but no common scale, a single proportional recording change plus the allowed horizontal shift is insufficient. This need not identify a retinal mechanism. If the ordering fails, stop before that interpretation.

## Freeze the comparison

* Use the same five rabbits as the [source audit](../../../repeat/Audit.md). The primary test uses the study key across blocks 1 and 2, both waves at 0.1, 0.3, 1, 3 and 10 cd·s/m², q from 0.5 through 2 and e = 10%. Check the source for the additional N1 level at 10. Exclude nonpositive peaks. Report eye and distinct animal counts. The five animals provide ten possible eye profiles, with timing and linkage uncertainties.
* Cross both consecutive block pairs, study and name keys and omission of the two conflicting identifiers. Repeat at 5%, 10% and 20% error on the five levels and on the first four without the strongest reading. Do not select a preferred setting after seeing results.
* Replay the known within-block contrast of 0.01, 0.1, 1 versus 0.03, 0.3, 3 at nominal q = 3 and 10% tolerance. Include the already studied shortened comparison on the two stronger pairs. This is a known nominal stimulus comparison within sessions. It cannot measure effective input between visits.
* Check the common-scale solver against an independent implementation. Include cases where the additional constraint changes the decision and cases with no added information. Report a negative result even if no real example is informative.

## Parallel work within the assessment

```mermaid
flowchart LR
  P[Fix comparison and limits] --> M[Two-wave model]
  P --> I[Independent calculation]
  P --> D[Source and wave keys]
  M --> V[Compare both solvers]
  I --> V
  M --> R[Run control comparisons]
  D --> R
  V --> C[Decide whether a common gain check adds value]
  R --> C
```

The root task register counts this as one branch of the ongoing review. Worker timings for the separate [Amdahl check](../parallel/README.md) do not include the research tasks.
