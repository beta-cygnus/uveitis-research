# Could a visibility filter discard eyes with falling ERG?

**Possibly, even if fully blocked scans are set aside.** In one rat study, the control plots require some overlap under a specific reading of the denominators. That conclusion weakens sharply if the unit changes. The plots cannot establish whether a vitreous grade fell while damage rose in the same eye.

This is a post hoc check of [Zhao et al., 2016](https://doi.org/10.18240/ijo.2016.10.03), using the [publisher PDF](https://gjyk.ijournals.cn/en_publish/2016/10/20161003.pdf). The [analysis scope](PLAN.md) followed initial inspection. We subsequently added the common-axis check and sensitivity to missing links. No treatment contrast or eye assignment is involved.

## What is actually linked?

* **Activity.** Figure 1E1 (p. 1384) numbers 16 overlapping eye histories. The masked clinical score (p. 1382) mainly describes anterior signs, including opacity. Numbers do not recur beside ERG or tissue values. The early and late bars in 1A/C summarize periods, distinct from two individual ERG dates.
* **Electrical response.** The results (p. 1384) explicitly describe serial measurements of the same eye. Figure 3 (p. 1385) reports eight control rats and 16 eyes, yet the ERG methods (p. 1383) say six rats per group. The authors report means ± SD and repeated experiments. They do not give a usable eye roster, qualification flags or the averaging hierarchy. We compare day 10 with day 40 for the 0.01 b-wave, panel B1. B2 and B4 repeat that series on other plots. D1 is a separate 3.0 b-wave check.
* **Anatomy and visibility.** OCT is reported only on day 40. Figure 4 (p. 1386) uses 12 eyes from seven to eight rats per group. Table 1 (p. 1383) combines signal, infiltrates and morphology. Scores 2 and 3 include low or very low signal. Score 4 means a blocked signal. The selected OCT and histology examples correspond, with no ERG key. Figure 2D reports terminal outer nuclear layer (ONL) thickness in the 16-eye control group. There is no earlier matched tissue measurement.

## Conservative lower counts

Allow each chart anchor to shift by up to two original pixels. Assume the bars summarize the indicated units with equal weights, paired ERG units across dates and a common 16-eye control roster containing the 12 OCT eyes. Different-eye exclusions can be maximally unfavorable. No independence assumption is needed.

| ERG interpretation | Strictly lower B1 on day 40 | Also OCT score >1, using mean alone | Also OCT score >1, using mean and SD | Same, after losing two links |
|---|---:|---:|---:|---:|
| 16 eye records per date | ≥9 eyes | ≥2 | ≥4 | ≥2 |
| Both eyes of six rats | ≥7 eyes | 0 guaranteed | ≥2 | 0 guaranteed |
| Six rat means | ≥4 rats | 0 guaranteed | 0 guaranteed | 0 guaranteed |

For rat means, each decline requires at least one declining eye only with the same eyes and weights at both dates. Unknown rosters or SDs calculated over independent experiment means remove the positive eye-level guarantee. Zero in a bound allows uncertainty and does not establish zero observed overlap.

**How much depends on blocked signal?** Assuming one integer Table 1 grade per eye, enumerating all 12-eye histograms with a common linear axis leaves just two eyes at score 2, seven at 3 and three at 4. Nine have a low or very low but unblocked score. At least two of these nine must be among the ≥9 B1 declines on a 16-eye roster. That guarantee disappears with 12 ERG eyes, two lost pairings or ±3 pixels. The histogram is conditional, particularly if grades were averaged. A score >1 in an average does not uniquely identify a signal category.

**Other sensitivities.** At ±2 pixels, a strict drop exceeding 20% of a positive first amplitude gives ≥5 of 16 declines. Combining that count with the OCT mean and SD alone gives no guaranteed overlap, or ≥1 with the integer-grade assumption including blocked eyes. This cutoff is illustrative. The 3.0 b-wave gives ≥8 strict declines in 16 eyes. Assuming per-eye period means in Figure 1A/C gives ≥5 early-to-late clinical declines and no guaranteed overlap with the ≥9 B1 declines. Neither period averages nor electrical changes resolve the day-specific vitreous question.

**What about tissue?** If Figure 2D is also based on one summary per eye over precisely those 16 eyes, the mean terminal ONL in the B1 decline / OCT >1 intersection can be at most 29.2 µm for a subset of ≥4, or 33.1 µm for ≥2. These are upper bounds on a subset mean. There is no estimate of tissue change or localized injury. Optical transmission and recording quality can affect the ERG itself.

For an existing archive, retain counts and reasons for low-signal exclusions and verify the shared roster before interpreting a clearer-image subset. These plots supply no standalone validation of an inflammation, anatomy and function trajectory.

## Recheck offline

Run `python limits.py` to verify [12 stored scenarios](limits.csv) and `python test_limits.py` for six arithmetic and enumeration tests. Both use the standard library. The CSV uses `px` for chart tolerance, `B1` etc. for lower counts of declines, `low` for OCT scores >1, `joint` for overlap with B1 declines, and `early_late` for the separate clinical comparison. Integer columns use independently enclosed mean and SD unless marked `shared`, which also requires one common axis. A blank ONL bound means the subset may be empty. Results are deterministic bounds, without sampling intervals.

1. For a vector with positive mean at least m and population SD at most s, Cauchy–Schwarz on its positive entries gives at least ceil(n m² / (m² + s²)) positives. For paired differences, use the sum of endpoint SDs as an upper bound. Sample SD is also conservative. For B1, the worst mean gap is 72 pixels and the SD bound is 66 pixels. The common positive scale cancels. For OCT apply the same inequality to score minus one. The mean-only bound uses the maximum grade of four.
2. For k declines, l qualifying OCT scores and h unusable ERG pairs, at least max(0, k + l − 16 − h) qualify jointly. With equal endpoint counts and h unmatched pairs, pair the unmatched values arbitrarily to complete the mathematical comparison, then discount all h. This argument cannot fix unknown endpoint counts. For a subset of size at least j, the ONL mean is at most the full mean plus SD × √((16 − j)/j), by the between-subset contribution to variance.
3. Integer enumeration tries both SD divisors 11 and 12. The shared-axis test asks if one line y = intercept − slope × score fits both ticks, the mean and the upper SD cap. It eliminates the intercept and checks inward and outward rational bounds on the square root. A witness within two pixels places ticks 0 and 4 on rows 339 and 105. The inferred histogram changes if the tolerance widens.

Chart readings in [limits.py](limits.py) use zero-based vertical coordinates from the top of the original embedded JPEGs in PDF pages 4–6, in order 856×1422, 856×1709, 2131×2705 and 2131×1696. Tick pairs are (value, row), followed by mean and upper-cap rows for the control series. Figure 3 uses first and last open circles. Figure 4A uses the left bar. Varying anchors by 1, 2, 3 and 5 pixels tests graphical sensitivity only. PDF SHA-256 `638aa25702aafa0ae0f227f850d51e037db8416b76aeb11cc67aee53f1821308`.

**Source limits.** The [article record](https://pmc.ncbi.nlm.nih.gov/articles/PMC5075650/) and publisher PDF yielded no linked eye table. Targeted searches of the author group, English and Chinese thesis terms, supplementary material and data repositories did not locate a public key. The same group's [earlier 50-day study](https://pubmed.ncbi.nlm.nih.gov/25125599/) describes a separate clinical and retinal assessment. [Gadjanski et al.](https://pubmed.ncbi.nlm.nih.gov/21586286/) address OCT and histopathology in rats. Neither source establishes the missing ERG links here.
