# How much local loss can a global signal hide?

**A stable full-field response can coexist with complete loss of a small region’s contribution.** Suppose a region initially contributes 10% of a scalar electrical response. Losing its entire contribution leaves 90%. Starting at half saturation with unit exponent, 25% more effective light increases the response of the remaining retina by a factor of 10/9. The recorded ratio is then exactly 0.90 × 10/9 = **1.00**. In the reverse direction, the earlier effective light was 20% below the later value.

Every quantity in this example is hypothetical. The region contributes 10% of the **signal**. No retinal area, sector count, image grade or clinical threshold supplies that number. Neither the loss nor the light change is estimated for an animal. The model tests the information content of an endpoint.

## What this could change in a lab

For a regional lesion, deciding that function is preserved based only on a stable full-field ERG requires more evidence than the amplitude. Check whether the archive has a regional functional readout, corresponding retinal fields and comparable optical and recording quality. If these are unavailable, report the full-field amplitude as its own outcome. Leave regional preservation unresolved.

The [ISCEV full-field standard](https://doi.org/10.1007/s10633-022-09872-0) describes a generalized retinal response. [Two human MEWDS courses](../linked/README.md) describe persistent field defects despite recovery of a full-field response. These motivate the distinction. They do not calibrate a mouse. [Other evidence](../evidence/README.md) challenges even a positive additive model.

## What the model allows

Keep the rest of the retina unchanged. Allow effective light from unchanged to 25% higher, initial saturation 0.5, unit exponent, and opposite recording errors up to 5% per visit. Each interval in the table optimizes over all of those uncertainties together.

| Initial share of global signal | Largest regional loss compatible with unchanged amplitude | Smallest regional loss guaranteeing a measured fall of at least 20% |
|---|---:|---:|
| 5% | 100% | Impossible |
| 10% | 100% | Impossible |
| 25% | 74.3% | Impossible |
| 50% | 37.1% | 69.7% |
| 100% | 18.6% | 34.9% |

These limits address two different questions. Equality at one compatible setting is sufficient to hide loss. A guarantee must hold at **every** allowed setting. “Impossible” means no regional loss can force that global drop for every setting. A particular observation can still fall by that much.

**A test in the opposite direction.** A region contributing at most 10% cannot by itself produce a 20% global fall under the same assumptions. The lowest possible ratio is 0.90 × 0.95/1.05 = 0.8143. This exclusion vanishes at an error allowance of 1/17 ≈ 5.88%, if effective light may decrease enough, or if the remaining retina also loses response. This challenges a set of assumptions, without identifying a mechanism.

**What if other regions change?** At a 25% initial share, allowing the remaining retina to gain up to 10% raises the largest hidden loss from 74.3% to 100%. If an entire comparable region were only known to cover 10% of a responsive field and density varied by up to a factor of two, its baseline weight could range from 5.3% to 18.2%. That illustrative calculation requires a complete field and a defensible density bound. It cannot be transferred to [scored OCT sectors](../anchors/README.md).

## Two ways to break the model

1. **Different regional gains.** Hold the regional share at 25%, effective light gain at 25%, unit exponent and recording error at zero. If the region is initially far from saturation and the rest is at 90%, a 24.9% local loss exactly offsets the optical change. Interchange the saturations and a 75.5% loss gives equality instead. The [two-region results](heterogeneous.csv) use each region's own gain. A single baseline weight cannot in general be applied after optical changes.
2. **Different peak times.** Consider three fictional voltage samples for the rest of the retina, (0, 1, 0), and a delayed region, (0, 0, 0.4). Removing that region changes the waveform but leaves its peak at 1. A contribution (0, −0.2, 0.3) instead reduces the summed peak to 0.8, so removing it **raises** the peak by 25%. Electrical peaks need not add. This is a counterexample, not a physiological trace.

See the [equations and input limits](METHOD.md), [plan](PLAN.md), [scenario grid](scenarios.csv) and [optical comparison](../optics/README.md). No observations are pooled across species or examples.

## Reproduce offline

From here, with Python 3.11+ and the standard library, run

```sh
python -B response.py
python -B response.py --share 0.25 --r 1 --loss 1
python -B challenge.py
python -B test_response.py
python -B decimal_check.py
```

Only the explicit `--write` flag to the first or third command rebuilds a fixed table. A custom scenario prints JSON and leaves the tables untouched. The independent decimal checker evaluates 1,665 common-gain cases, 1,260 finite reverse-direction optical comparisons and 324 unequal-gain cases. Agreement checks the arithmetic only.
