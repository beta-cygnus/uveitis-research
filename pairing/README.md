# One unknown eye match can reverse the comparison

**Keep the eye key across modalities.** Even with both complete vitreous and structural histories in hand, pairing the two structural histories with the wrong eyes of **one mouse** could reverse which group shows more frequent structural grade increases. This is a constructed example compatible with [published bilateral curves](../source/README.md). We have no evidence of an error in the original study.

## The same 12 eyes and the same three rises

Start from the [Shome et al. plots](https://doi.org/10.3390/biomedicines11072022) and the [nominated reading](../source/PROVENANCE.md). At every week and for each grade separately split each total as evenly as possible, putting the lower value first. For example, 7 becomes (3,4). This produces two possible tracks per measure per mouse. Now **exchange just mouse 1’s structural tracks for all 12 visits**. Keep all grade values and the remaining mice fixed.

| Weeks 11 to 12 | Structural rise with a vitreous decline | Structural rise without a vitreous decline | Difference |
|---|---:|---:|---:|
| First matching | 2/5 | 1/7 | +25.71 percentage points |
| Exchange M1 structural tracks | 1/5 | 2/7 | −8.57 percentage points |

In M1, vitreous grades V went (3,4) → (3,3). Structural grades S could be (2,2) → (2,3) or (2,2) → (3,2). One drop, one rise. Their co-occurrence depends entirely on the match. The change of **34.29 percentage points** is calculated before rounding. Switching both labels in both measures together preserves all results.

Across all 132 eye intervals, the same exchange changes 9/37 versus 22/95 into 8/37 versus 23/95, from +1.17 to −2.59 points. Pooling mixes time and repeats animals. The late window was selected to illustrate the ambiguity. It has no confirmatory status. These histories cannot establish image quality, injury onset, association strength, function or treatment effect.

## The forced same-eye case answers a different question

In M4 at weeks 7–8, both eyes must decline in V and exactly one must rise in S. **A counterexample to universal stability does not establish a higher frequency of rises among eyes with a decline.** In that week, if opposing eye movements within each grade are excluded, M4 supplies the only simultaneous event. The fraction is 1/4 with a decline and either 2/8 or 3/8 without one. No exchange of structural sides can change it.

If the question is instead whether the eye with a decline differs from its fellow, start with the mouse-weeks where only one eye has a decline. A direction requires a structural rise in just one eye as well. M4 at weeks 7–8 cannot contribute that comparison. [The fellow-eye check](Fellow.md) identifies two informative mouse-weeks under the nominated readings regardless of the restriction on opposing changes, M5 at weeks 9–10 and M1 at weeks 11–12. Either side could carry the rise. Both examples have unequal starting grades in at least one component.

In this specific archive, eight original eye-visits would check the feasibility of that link. A different laboratory should select its own study, window and roster **before** viewing results. If eye correspondence or field coverage cannot be verified, keep the comparisons separate. If a lab already secures these links and reports the components separately, this check may add little.

## What the bilateral curves actually constrain

Let **D** be the number of eye intervals with a V decline, **R** the count with a fundus S rise, and **A** the count with both in the same eye. Thresholds are one grade. Compare `A/D − (R−A)/(N−D)` when both groups exist. R here counts rises and has no connection to the OCT retinal layer grade. Empty comparisons stay undefined.

| Nominated reading | Distinct (D, R, A) tables | D | A | Minimum difference | Maximum difference |
|---|---:|---:|---:|---:|---:|
| Weeks 7–8, no opposing changes | 2 | 4 | 1 | −1/8 | 0 |
| Weeks 7–8, opposing changes allowed | 74 | 4–7 | 1–6 | −6/7 | +6/7 |
| Weeks 11–12, no opposing changes | 8 | 3–5 | 0–2 | −3/8 | +5/9 |
| All weeks, no opposing changes | 712 | 24–37 | 1–9 | −25/99 | +243/1378 |
| All weeks, opposing changes allowed | 48,890 | 24–67 | 1–51 | −68/95 | +955/1064 |

The extrema use jointly attainable counts. Each row includes exact zero. The tables count distinct combinations of three counts. They do not weight histories or estimate probabilities. Across all six supported plot readings, both signs remain possible for weeks 11–12 and for all weeks pooled. No opposing changes means one eye cannot rise while its fellow falls within either recorded grade. A stable sum then fixes both values. Actual eyes can change differently.

### How far can the pooled difference move if only correspondence is uncertain?

In the nominated reading without opposing movements, seven mouse-weeks combine a falling V total and rising S total. Only M4 contributes twice. One of its weeks has a V decline in both eyes. Thus exchanging the complete S paths in any one mouse can move A by at most one. D is at least 24 because 23 mouse-weeks have a decline and both M4 eyes decline in one of them. D is at most 46 from this argument alone. The largest change in the difference is bounded by **132/(24 × 108) = 11/216**, or 5.09 percentage points.

[An explicit example](witness.csv) attains the bound. Each 12-digit string lists a constructed eye's grades in order, including leading zeros. With D = 24 and R = 26, exchanging M1 changes A from four to five. The difference moves from −1/27 to +1/72. With all six matches uncertain the attainable change reaches 11/36. Allowing different underlying trajectories as well gives the wider pooled ranges above. These limits assume the stated plotted totals and grade caps.

## Reproduce

The [analysis plan](PLAN.md) describes the exploratory choices. Source © 2023 Shome, Mugisho, Niederer and Rupenthal under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The examples, tables and reconstructed paths are our modified derivatives. No native eye data were provided.

From the repository root run `python -B verify.py --python-only`. To check the key steps separately, run

```sh
python -B pairing/compare.py
python -B pairing/independent.py
python -B pairing/relink.py
python -B pairing/coupling.py
python -B pairing/fellow.py
python -B pairing/test_compare.py
python -B pairing/test_fellow.py
```

* [All 144 settings](windows.csv) cover six readings, two rules, 11 weekly comparisons and one pooled summary. At a visit the state is the two V grades and two S grades. Per state, retain each attainable count combination. Extend every trajectory through week 12 even for a single early window. Keep V in 0–4 and S in 0–3. For each eligible reading the per-mouse minima of terminal grade-3 eye counts sum to six, so each minimum must hold. The independent implementation instead sums over possible terminal counts jointly. Encoding (D,R,A) in base 133 is exact because the largest possible count is 132.
* The [orientation check](coupling.py) keeps one full path per state and count combination, also tracking the difference in joint counts after exchanging S. Within this script and the witness, h is the joint count and a is the signed difference. It retains the individual mouse being exchanged separately from the other five. A separate forward and backward pass verifies weeks 7–8.
* The [84 matched examples](relink.csv) compare no exchange and each single exchange. Start 0 pools all weeks. The [example replay](relink.py) additionally passes the generated histories through the local checker in memory. Fictional clear flags include every row for this software test. All ERG fields are unavailable. No visibility status was recovered.
* The [within-mouse enumeration](fellow.py) tracks same-side and opposite-side rises separately. Tests reconstruct weekly eligibility by splitting each component independently and checking paths from both directions. The only sense of independence here concerns the calculations. They use the same six mice.
