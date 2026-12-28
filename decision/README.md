# Two small offline calculations

The first calculation addresses a pair of visits when only the sums of the two eyes are known. The second compares recorded amplitudes with the fellow eye and with baseline. The functions in [math.js](math.js) neither collect data nor contact a server.

## Grade changes

Supply bilateral vitreous and structural totals before and after, structural cap 3 or 4 and a change threshold of one or two. The vitreous cap is 4. Each eye is assigned an integer grade with the fellow fixed by the sum. Across all assignments the result gives the minimum and maximum number of eyes with both a fall in vitreous and a rise in structure. These local limits use no terminal constraints from a series.

A separate flag is true when the recorded structural sum rose and a compatible allocation exists with both underlying grades unchanged. This permits one missed structural category per eye only at the **earlier** visit, with vitreous at least 2 there and strictly falling in that eye. It does not depend on the chosen change threshold. This is one explanation under assumptions. It does not measure visibility or assess new injury.

## Amplitude comparisons

Supply positive right and left amplitudes at two visits, in matching units with the same measurement convention. Each value is a decimal string with up to seven integer digits and six fractional digits and maximum 1,000,000. These are software input limits. The three flags per side use the [same-eye, inter-eye and ratio comparisons](../repeat/README.md). Use 0% for a strict decline or 10%, 20%, 25% or 30% for an inclusive shortfall. Exact integer arithmetic protects decisions near a boundary. The reported thresholds are demonstrations only. If sides, signal, units or quality differ, interpretation stops.

## Checks

[Python](fixtures.py) computes grade-event limits using the change attainable in one eye and the possible overlap of two sets of eyes. A second calculation exhausts 550,625 paired histories and both thresholds. The [Node check](exhaust.cjs) compares the entire 21,060-input grid against the independent result's fingerprint, plus 127 explicit examples. It tests 190 amplitude examples and 6,485 additional comparisons, including large nearly equal products, and rejects 114 invalid cases. [Compact fixtures](fixtures.json) are synthetic.

```text
python -B -S decision/fixtures.py --full
node decision/exhaust.cjs
```
