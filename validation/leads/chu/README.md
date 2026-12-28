# Can an ordered group curve certify individual recordings?

**No.** In a Bristol-linked example, all or none of the individual profiles could pass an ordering check at the three strongest displayed levels, with identical group means and error bars. This is a mathematical counterexample based on a published chart. It does not identify what any eye did. For a retrospective check, use the original strength-by-strength peaks with their recording keys. Stop at the aggregate level if those links are unavailable.

## What the source shows

[Chu et al. (2016), Fig. 1K and Electroretinography](https://doi.org/10.1242/dmm.022475) report an acute ocular inflammation study with both scotopic waves measured. [Panel K, lower left of the original figure](https://pmc-oa-opendata.s3.amazonaws.com/PMC4852501.1/dmm-9-022475-g1.jpg) shows **b-wave** amplitudes in µV at eight strengths in cd·s/m², with the comparison reported at 18 hours. The horizontal positions are evenly spaced labels. The two series are groups, never treated here as earlier and later visits.

The legend gives LPS n = 6 and PBS n = 4. The [published caption](https://pmc-oa-opendata.s3.amazonaws.com/PMC4852501.1/PMC4852501.1.xml) ends with a mean and SD convention for graphs after describing panel L. We take the bars as sample SDs for this conditional calculation. Panel K does not establish whether n counts eyes or animals, or whether the same units contributed every point. We grant the strongest linkage assumption of the same n complete records per series. No sample count from another panel is used.

## Three-point stress check

The high-strength plateau offers a simple test of ordering where dispersion is large relative to differences in means. This subset was selected after viewing the chart. Passing it cannot certify the full curve. The rightmost three markers at 10, 31.6 and 75.28 have approximate horizontal pixel positions 275, 311 and 347. On the 750 × 1096 JPEG with origin at top left, the zero and 1,000 µV ticks fall near rows 1056 and 912.5. Subtract marker row from 1056 to get height. Each pixel is about 7 µV. The calculation is invariant to the vertical scale factor.

| Series | Approximate mean heights in pixels | Bar half-heights in pixels | Number passing at 10% error | Tested SD reading stress retaining both cases |
|---|---|---|---|---|
| LPS | 92.5, 94, 95.5 | 21.5, 23, 25.5 | 0 or 6 of 6 | ±3 px |
| PBS | 103, 104.5, 104.5 | 16.5, 15, 16 | 0 or 4 of 4 | ±1 px |

These are manual readings. Several caps overlap. The stress varies each mean height and bar half-height independently within the stated limits. It is a sensitivity check, with no confidence interpretation. At ±2 px the PBS construction no longer guarantees the result for the whole box. Both nominal constructions also work if the bars were SEM.

### Exact reason

For each column with mean m and sample SD d, give half of the hypothetical records the value m + d√((n−1)/n) and half m − d√((n−1)/n). The sum of squared deviations is exactly (n−1)d². Every assignment below preserves even the full marginal distributions of these constructed values.

* Keep high and low records in the same half across all three strengths. Every profile passes.
* Swap the two halves at the middle strength only. Every profile now has a disqualifying drop on the way in or the way out.

With the [relative peak-error convention](../../profiles/Method.md), the order check at 10% requires 9u ≤ 11v for every pair of readings u, v in increasing strength order. This permits a nondecreasing underlying curve. The script checks the adverse extremes of each pair using exact square-root comparisons. For the SEM alternative replace d by d√n. No waveform or individual record was reconstructed.

Run `python -B -S validation/leads/chu/order.py`. The [script](order.py) uses the listed readings. Optional `--image PATH` checks only the original JPEG digest. Derived marker readings credit Chu et al., *Disease Models & Mechanisms* 9, 473–481, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The constructions do not test group differences, revise the original analysis or demonstrate longitudinal change.
