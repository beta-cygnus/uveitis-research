# Can a full-field ERG hide a local loss?

**Yes. The size of the hidden loss depends on how much that region contributes to the measured waveform.** The studies below challenge assumptions in a sensitivity model. None supplies a spatial weight for a mouse with uveitis.

## Direct comparisons

* [Fortune et al.](https://doi.org/10.1167/iovs.03-0200) followed one primary macaque with an arcuate nerve fibre defect. The high-frequency part of the multifocal ERG declined in the corresponding region. The photopic full-field change was statistically inconclusive. This does not establish a stable full-field signal or a threshold for detecting b-wave loss.
* [An imaging and electrophysiology study of five relatives with Best disease](https://pubmed.ncbi.nlm.nih.gov/17102007/) reported normal full-field ERGs alongside local response depressions that matched lesions on retinal imaging. This compares locations within a family. A normal reference classification gives no estimate of change from an earlier visit.
* In [103 glaucoma eyes and 42 controls](https://pubmed.ncbi.nlm.nih.gov/20936059/), early-stage discrimination by the photopic negative response was better for 15° focal recordings (ROC area 0.863–0.924) than full-field recordings (0.666–0.748). Stimuli differed in colour as well as extent. These are classification results for another component.

## When a spatial weight fails

**Area.** In [two healthy observers](https://doi.org/10.1007/BF00142592), smaller fields across 2.25–144 square degrees gave smaller responses but higher response per unit area. In [six cats](https://pubmed.ncbi.nlm.nih.gov/1484690/), b- and d-waves scaled differently across field sizes. Narrowing an illuminated field and losing tissue within that field are distinct comparisons.

**Timing.** [A primate study](https://pubmed.ncbi.nlm.nih.gov/12824276/) found that summed local waveforms resembled a full-field response, yet central responses were slower. Even when voltages add, the peak of a sum need not equal the sum of peaks. A peak-to-trough amplitude needs stable waveform timing and shape or independent evidence that the scalar approximation works.

**Optics.** [A scatter study in 13 observers](https://pubmed.ncbi.nlm.nih.gov/12477012/) found lower central and higher peripheral multifocal response densities. Even uniform light changes can yield unequal regional gains if saturation differs. For additive positive contributions and an unchanged background retina, let `e` be the recording error ratio and `w` the baseline regional response share.

```text
r/e = (1−w) g_rest + w g_region (1−L)
g   = (1−w) g_rest + w g_region
r/e = g (1−w_eff L)      where w_eff = w g_region / g
```

In a fictional example, `w=0.2`, `g_rest=1`, `g_region=2` and half the regional response lost give `r/e=1`. Using baseline share with global gain 1.2 would predict 1.08. The effective share is one third.

**Check across strengths.** Extend the rising curve in the [optical analysis](../optics/METHOD.md) to three or more comparable strengths in the same eye. Let `X` and `Y` be positive earlier and later amplitudes free of recording error. Assume one earlier maximum `M`, constant effective input ratio raised to the same exponent `T = q^n > 0`, common regional gain at each strength and constant `C = 1−wL > 0`. Then `X/Y = [1 + (T−1) X/M] / (CT)` must lie on a straight line against `X`. Curvature beyond feasible joint errors rejects this combination. Both axes share the same uncertain earlier value. A straight line alone cannot separate `w` from `L`.

With only input order and an unknown response ceiling, [two explanations](Identification.md) can reproduce all observations exactly with different losses and optical attenuation.

**Archive decision.** Without support for common gain, stable timing and an unchanged remainder of the retina, keep the result conditional. A full-field ratio alone cannot separate the effective share from the regional loss. A result incompatible with one assumed share rules out that scenario only.
