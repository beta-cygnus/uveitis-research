# Can a bilateral total answer a fellow-eye question?

**Two mouse-windows must be informative, but either eye could carry the structural rise.** The [nominated chart reading](../source/README.md) of [Shome et al., 2023](https://doi.org/10.3390/biomedicines11072022) combines the two eyes. In each scheduled interval call a mouse informative when exactly one eye has a vitreous grade (V) decline and exactly one has a fundus structural grade (S) rise. Ask whether these changes occur on the same side. An eye with no threshold change is still needed to establish eligibility. This is a comparison of directional changes in recorded grades.

## Which records would settle it?

| Mouse and weeks | Bilateral V | Bilateral S | Implication |
|---|---:|---:|---|
| M5, 9→10 | 6→5 | 3→4 | Exactly one decline and one rise. Starting S grades differ. |
| M1, 11→12 | 7→6 | 4→5 | Exactly one decline and one rise. Starting V grades differ. |
| M4, 7→8 | 6→1 | 3→4 | V must fall in both eyes. This forces a same-eye co-occurrence but disqualifies a fellow-eye comparison. |

Both informative cases follow from integer changes totaling −1 and +1. In either component, two eyes changing in the same direction by at least one category each would require at least two categories of total change. The odd starting totals preclude perfectly matched starting grades.

**Archive decision.** For a feasibility check in this study, verify both eyes at both visits for M5 and M1, including original laterality across modalities, comparable fields, view quality, scale and opportunity for change at baseline. That is eight eye-visits. If linkage fails, stop the orientation comparison. If usable, lock and check the entire eligible roster, preserve ties and exclusions and count distinct animals. Do not infer preferential progression from two selected windows. For another lab these dates have no special status. Ask whether its archive preserves those fields and paired original grades before planning any analysis. A structural change alone cannot establish a functional decline.

## Sharp support

Each week has six mice, hence 12 potential eye observations at each end and at most six informative mice. The first column of counts forbids opposing signed changes **within each component** across the entire series. A constant sum then fixes both scores. The other column allows opposing changes, including increases masked by declines in the fellow eye.

| Weeks | No opposing changes | Possible contributors under this rule | Opposing changes allowed |
|---|---:|---|---:|
| 1→2 | 0 | — | 0 |
| 2→3 | 0–1 | M2 | 0–3 |
| 3→4 | 0 | — | 0–4 |
| 4→5 | 0 | — | 0–5 |
| 5→6 | 0–1 | M6 | 0–5 |
| 6→7 | 0 | — | 0–5 |
| 7→8 | 0 | — | 0–5 |
| 8→9 | 0 | — | 0–6 |
| 9→10 | 1–2 | M5 required, M4 possible | 1–6 |
| 10→11 | 0 | — | 0–5 |
| 11→12 | 1–2 | M1 required, M3 possible | 1–5 |
| **All 66 mouse-windows** | **2–6** | **2–6 distinct mice** | **2–49, from 2–6 mice** |

For **every** supported count k in any row, same-side counts range from 0 through k with exactly k minus that count on opposite sides. Pooled across 11 weeks, the same-minus-opposite count ranges from −6 to +6 under the first rule and −49 to +49 under the second. These are feasible sets, with no assigned probabilities. A mouse can contribute at most once under the first rule for this reading. Under the second it can contribute repeatedly.

**Why direction is lost.** Exchanging the left and right S histories of a mouse at every week preserves the reported totals, terminal condition, caps, eligibility and restrictions. It reverses the same versus opposite classification in every informative interval. This symmetry alone rules out a uniquely signed preference. Full path enumeration additionally verifies every split of k. It does not imply that the conditional probability of either direction is one half.

**Post hoc baseline check.** Requiring both starting grades tied across eyes removes both guaranteed intervals. Under no opposing changes only M2 at 2→3 could then contribute, giving 0–1 windows in total. Allowing opposing changes yields 0–6 windows from 0–4 mice. This stress test illustrates baseline imbalance. Exact matching is not an eligibility requirement for the primary description.

## Reproduction

From this folder run `python -B fellow.py` and `python -B test_fellow.py` with the standard library. Use `--root DIR` for a different trusted repository containing the source folder. Input is the single nominated A3a/A2d reading for weeks 1–12 from the project's modified plot transcriptions under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes in chart interpretation, visit labels, side linkage, gradability or thresholds can alter the result.

Each weekly state splits V into two 0–4 scores and S into two 0–3 scores. For each possible state carry the attainable pairs of same and opposite counts from week 1, advancing to week 12 even when only one interval contributes. The minimum numbers of terminal S grades equal to 3 are 1, 1, 1, 2, 1, 0 across the six mice. They add to the stated six, so each minimum is necessary. Combine the remaining mouse-level supports with exact addition, tracking distinct contributors. Independent forward and backward checks for V and S separately reproduce weekly eligibility. These calculations do not establish comparable visibility, tissue injury, functional change or effects of an intervention.
