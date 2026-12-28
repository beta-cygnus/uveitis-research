# Can a fellow-eye ratio reverse the sign?

**Yes, in the same published animal.** The right eye's light-adapted b-wave rose about 43% between baseline and week four. Its ratio to the left eye decreased about 8% because the left eye rose even more. At day three, the right-eye fall crossed 20% but the change in the ratio did not.

[Mazza et al., Figure 5 and Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6238985/#i2164-2591-7-6-2-t03) report one illustrated rabbit repeatedly measured with the same light-adapted endpoint. The [image-only table](https://pmc-oa-opendata.s3.amazonaws.com/PMC6238985.1/i2164-2591-7-6-2-t03.jpg) runs from week four on the left to baseline on the right. For the baseline, day-three and week-four comparisons, the arithmetic uses the printed amplitudes in µV and recomputes the ratios to avoid rounding intermediate values. The [comparison script](rabbit.py) reports the relative change in each eye and in the ratio, including a ±0.05 µV rounding scenario. Both conclusions survive that scenario.

The [paper](https://doi.org/10.1167/tvst.7.6.2) describes a separate ocular safety setting with no clinically evident intraocular inflammation. Its ten retained animals contribute to other summaries. This illustration has one paired animal, with no per-record acceptance verdict verified and no proof of a disease mechanism. Table 1 gives fitted dark-adapted endpoints. We do not assume that a dark-response example belongs to this same animal. No original figure is redistributed.

If a proposed source has only a right-to-left ratio, preserve it as such. A lab needs the earlier and later amplitudes in both eyes to determine which eye moved and by how much. See the [different primate comparison](../../../adjacent/README.md).
