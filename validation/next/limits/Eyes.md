# Test who would have to share a gain

Open [Waves.html](../../../Waves.html) locally and choose **Individual eyes**. This view tests actual input profiles. The separate [Group means view](Use.md) reports a minimum added shift under a group model. Neither can identify the cause of a difference.

## Three-minute check with no archive

1. Choose **Illustration · four eyes**. Each group has two animals, each contributing one eye. At G = 1.10 and zero added shift, one gain for each animal works. One per group fails.
2. Choose **Illustration · two bilateral animals**. The measurements stay the same. The same two eyes in each group now belong to one animal. Sharing a gain within an animal fails in this version. Separate eye gains still work. Confirm side, animal and equipment assignments before choosing a model.
3. Try **Shayan · simulated week 12** at G = 1.15 and 20 µV. One gain per group would require more than the stated allowance. Separate gains per animal can fit. Check week 8 separately. Both examples use the [Mdx means construction](mixedwitness/README.md), rounded to six decimals. The [separate chart-dot test](mixedwitness/Dots.md) uses different invented follow-ups. No original Shayan identity or baseline is supplied by either test.

## Use an existing archive

Identify a single comparison for which the answer would change interpretation. Confirm the original protocol, inclusion log, eye and animal keys, common stimulus, reference, repeated accepted recordings, wave definitions and intended weights. Verify that the same records contributed to both group means. Keep a separate complete eligibility list and retain reasons for missingness. A pasted table cannot detect an omitted eye or a false link.

Select **Clear table**. Paste a comma- or tab-separated table with the following header. The example is fictional.

```csv
group,animal,eye,a0,b0,a1,b1
R,A1,L,100,300,100,300
R,A2,L,300,500,300,500
V,B1,L,100,300,108,324
V,B2,L,300,500,276,460
```

* Use group R for the reference group and V for the comparison. Use L or R for side. A short code unique to one animal must be the same for its two eyes. Use anonymous codes. Keep the source crosswalk on site.
* Enter two to 256 eyes, one per row. Each included animal has equal weight within its group. Its eyes share that weight equally. Stop if the published weights differ. The format represents one stimulus and one date pair. The first visit has suffix 0 and the later visit 1.
* Use positive magnitudes in µV. Measure a from baseline to the negative trough and b from that trough to the b-wave peak. A signed peak P = b − a can be negative. Use plain decimals without units, quotation marks or embedded thousands separators. A blank or zero amplitude is rejected. Verify every zero in the source before deciding what it means.
* Set the gain ceiling G and per-eye net shift U using independent technical evidence where available. Select **Compare gain models**. Inspect group means and counts against the archive. Editing clears results until recalculation. No rows are transmitted. Print includes summaries and assumptions only. Treat small counts and group statistics as potentially identifying.

## Interpret the four rows

Each row asks whether the two **mean changes** can agree between groups for both a and b under one correction. The common change need not be zero or the same for both waves. One gain can be shared across the entire roster, across each group, within each animal or only within each eye. In every case one signed net shift per eye acts on both waves and can differ between eyes. Each corrected final amplitude must stay nonnegative, even when the corresponding mean is positive.

| Label | Interpretation |
|---|---|
| Gain only | A permitted scale choice works with no added shift. |
| Fits with shift | Some added shift is needed. The entered limit allows a fit. |
| Over shift limit | A peak fit is possible. The allowed offsets are insufficient. |
| No peak fit | No permitted set of gains can reconcile peak changes. An offset shared by the two waves cannot resolve this. |

**If the verdict changes across rows, verify which archived sessions and channels could actually have shared the same gain.** An arbitrary gain per eye is a sensitivity scenario. The program does not fit a longitudinal response for each eye. If the roster, reference or gain assumptions cannot be justified, keep the interpretation conditional. The [crossed-profile example](handoff/README.md) shows that equal-weight permutations can preserve the entire group result while changing individual trajectories. The [peak and flicker comparison](intraday/README.md) illustrates a separate challenge using another signal.

## Exact calculation and checks

For an eye let w be its normalized weight, negative for R and positive for V. The target is the sum of w(a₀, P₀). A block sharing reciprocal gain h contributes the sum of wh(a₁−u, P₁) over its eyes, with 1/G ≤ h ≤ G and −U ≤ u ≤ min(U, a₁, b₁). Before scaling, the first coordinate thus lies in an interval [lo,hi] and the second is fixed at p. Multiply this horizontal segment by the allowed positive h. It sweeps out a convex polygon, which can collapse to a segment or a point.

To test whether the target belongs to the sum of these polygons, the [solver](profiles.js) checks both supporting lines for every edge direction. Each edge of the sum is parallel to an edge in some summand. Check the horizontal and vertical directions and the normals (p,−lo) and (p,−hi). For each normal, sum the smallest and largest possible projections independently over the blocks. This is quadratic in the number of blocks. It avoids enumerating all gain and error choices. Integer arithmetic after a common rescaling preserves signed peaks and boundary equalities. A [separate convex hull calculation](profilecheck/README.md) checks small synthetic inputs directly.

The optional distance D is total variation between normalized contributions to the two **later** signals. It requires nonnegative individual peaks and a positive mean peak. A dash leaves the signed feasibility test intact. See the [derivation](mixingproof/README.md) for why D alone cannot identify a fit. The [pure-gain check](handoff/README.md) instead uses the earlier shares to limit apparent distortion under unchanged individual responses.

Example starting values are bilateral means adapted from [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [builder](examples.py) duplicates each starting mean within mouse and constructs hypothetical follow-ups matching [Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312) group summaries.
