# An independent check using the height of the error bars

**Three to six of six structurally positive right eyes could have had clinical grade below 2 on day 14.** The lower bound follows without relying on a particular spacing between score categories. It needs complete paired eye measurements, the authors’ right-eye description and ordinary standard errors (SE) of rat means. Discard the whiskers and the range is **one to six**.

## Readings and assumptions

* [Crabtree et al., clinical evaluation and Figure 1](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0270972#pone-0270972-g001) specify masked grading, eye scores 0, 0.5, 1, 2, 3, 4 and one bilateral average per rat. Grade 2 is the first anterior-chamber haze category. A lower grade need not signify a normal eye or a clear retinal image.
* [Figure 3c](https://doi.org/10.1371/journal.pone.0270972.g003) gives positive structural dots in 4/4, 1/5 and 1/5 eyes from left to right. The caption specifies that each point averages two blinded observers of one eye. The article assigns terminal histology to right eyes. A general statistics sentence also mentions bilateral averaging of histology. We give priority to the specific description and Figure 3 caption. If histology actually combines both eyes or the rosters differ, withdraw the right-eye inference. The structural dots describe a single terminal assessment. They cannot identify when a change occurred.
* On the 700 × 480 [Figure 1](https://doi.org/10.1371/journal.pone.0270972.g001) image, the 0 and 2 ticks are near y=425 and 6 from the top. The three day-14 bar tops are near 216, 394, 362, and upper whiskers near 152, 381, 331. We used heights 209, 31, 63 and extensions 64, 13, 31 pixels. Allow ±3 or ±4 pixels independently on each **length**, plus a scale anywhere from 208 to 210 pixels per grade. These are reading stresses, not statistical intervals. Figure 1 labels SE. The text's histology SD is a separate statistic.

## Why the bound holds

Let x be a rat’s bilateral mean, m the group mean, n the rats, and e the sample standard deviation of x divided by √n. A right-eye score of at least 2 requires x ≥ 1 since both scores are nonnegative.

1. The largest x is at most m + (n−1)e. For an upper deviation d the n−1 other deviations sum to −d, so their squared sum is at least d²/(n−1). The whole squared sum is n(n−1)e².
2. The smallest x is at most m − e. Subtract the minimum from all n observations. The squared sum of these nonnegative differences cannot exceed the square of their sum. Rearranging gives e ≤ m − min(x).

Even with ±4 pixels, the last two groups have maxima at most (35 + 4×17)/208 and (67 + 4×35)/208, both below 1. Each contributes its one positive eye. The first group has minimum at most (213 − 60)/208, below 1. All four are structurally positive, adding at least one. With no SE, the second group's entire sum of rat means is ≤5×35/208, below 1, still forcing its one overlap.

[The check](moments.py) verifies both attainable extremes using hypothetical scores on the actual grid and no real identities. It also rules out reading the whiskers as sample SD of rat means on that grid at these tolerances. The second bar forces a sum of three quarter-units across five rats. Even its most even distribution has SD 0.137, above the allowed 17/208. This does not prove which calculation produced the plot. If the SE convention is unresolved, retain the means-only result.

```text
python -B -S moments.py
```
