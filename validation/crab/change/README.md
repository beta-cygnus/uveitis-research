# Does the clinical score actually fall in the eye with terminal structural findings?

**Even zero right-eye falls is consistent with the two dates.** Among the six positive right eyes, every eye could also have fallen. By contrast, at least one of the same six animals must have a lower *bilateral average*. Knowing the direction of the rat’s average cannot identify the right eye’s course.

We compared day 12 with day 14 alone using [Crabtree et al., Fig. 1](https://doi.org/10.1371/journal.pone.0270972.g001) and terminal [Fig. 3c](https://doi.org/10.1371/journal.pone.0270972.g003). The authors describe days 12–13 as the peak in the first series. Day 12 need not be anyone’s personal peak. We condition on the same complete animals, bilateral grades and day-14 right-eye histology. The [article](https://doi.org/10.1371/journal.pone.0270972) specifies the right eye and two masked readers, with individual eyes in the caption. Its general statistics sentence also refers to averaging histology across eyes. Withdraw the same-eye interpretation if the latter applies. Positivity is a terminal finding only. These data cannot establish new injury, a change in histology or improvement between visits.

## Attainable counts out of six

| Quantity decreasing from day 12 to 14 | Sample SE of rat means | Nonzero spread only | Means only |
|---|---:|---:|---:|
| Right eye, any amount | 0–6 | 0–6 | 0–6 |
| Right eye, at least 1 point | 0–5 | 0–6 | 0–6 |
| Bilateral average, any amount | 1–5 | 1–5 | 1–5 |
| Bilateral average, at least 1 point | 0–2 | 0–4 | 0–4 |

One point means arithmetic difference ≥1. The paper’s single-eye categories are 0, 0.5, 1, 2, 3 and 4, with uneven spacing. “Any” includes a 0.5 eye or 0.25 average change. Endpoints are separate sharp extrema over compatible records, without assigning probabilities. No ordering of the other days is imposed.

**Why the distinction matters.** In the first bar all four rats have structural positives. In quarter-units their bilateral scores total 19 → 16. At least one average must fall. Four falls would require a total decrease of at least four quarter-units. An example of compatible bilateral quarter-units is (2, 3, 4, 10) → (1, 6, 3, 6). In this purely mathematical illustration, taking the smallest permitted right-eye scores at day 12 and largest at day 14 gives zero right-eye falls. Reversing these choices gives four right-eye falls of at least one point with unchanged bilateral records. This is an existence proof without individual linkage.

The [independent construction](audit/README.md) shows that even if the rat averages were paired perfectly over time, exchanging both clinical eye tracks once per rat can turn zero right-eye falls into six. The tissue side stays fixed. This is a mathematical ambiguity in unlabelled summaries, with no evidence of an actual labeling mistake.

## Reproduce

Run `python -B -S changes.py` here. The script self-checks matching against direct permutations, verifies the example and prints the bounds. Read the three positions within each day left to right. The numbers of rats are 4, 5, 5, with 4, 1, 1 positive structural grades. In the 700 × 480 Figure 1, use 209 pixels per grade, y≈425 as origin. Bar height and upper error length in pixels are (248,95), (20,14), (52,24) at day 12 and (209,64), (31,13), (63,31) at day 14. All reported extrema agree for ±2, ±3, ±4 and ±6 pixels separately on each length. These are graphical tolerances.

Enumerate attainable sorted bilateral profiles at each date in quarter-units q. Compare the height to 209 × mean(q)/4 and, when used, the squared arm to 209² × [n Σq² − (Σq)²] / [16 n²(n−1)]. Nonzero spread requires unequal rat scores within each bar. With no error information, keep every profile passing the mean. Account for the three sets of rats separately and sum the bounds without comparing groups.

For a fixed pair of profiles, take each earliest eye’s highest feasible value and each latest eye’s lowest for the maximum. Match increasing early scores to the smallest remaining late score whenever the threshold is reached. A smaller early score cannot beat a larger remaining late one if it fails on the smallest. A successful match can exchange partners with any larger early score without reducing the maximum. Reverse the roles and use the complementary integer threshold to maximize nonfalls. Among h positive rats the maximum is the smaller of h and the maximum falls. The minimum is the larger of zero and h minus the maximum nonfalls, since positivity is unlinked. No measured eye pair is inferred.
