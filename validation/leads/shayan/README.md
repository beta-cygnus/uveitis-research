# Can anonymous ERG dots rule out a common direction of change?

**Yes, conditionally at the eye level. All five bilateral averages could still move together.** Keep the animal, side, reference visit and technical verdict when checking a laboratory summary. A group mean, even supplemented by the mouse-level SEM, cannot resolve this question for a particular eye.

[Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312) report changes from week 0 in dark-adapted b-wave amplitude. In [Figure 4B](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp), each series displays ten eye markers at weeks 8, 10 and 12. Assume these are one marker per eye for the **same ten eyes**, all measured comparably, each using its own unchanged reference. Subtracting two changes then cancels that reference. This makes a change in µV between visits meaningful under any proposed matching. Absolute levels and percentage changes remain unidentified.

## What the chart forces under those assumptions

Every assignment requires at least one increase and one decrease in **each** adjacent displayed interval of each series, on both chart readings, even allowing four pixels of error in either direction on each marker and tick. The table uses the [first reading](../../../mouse/marks.csv) and **two** pixels. The series labels identify separate displays. An interval spans two weeks unless marked 8→12.

| Display | Weeks | Eyes increasing, of 10 | Eyes decreasing, of 10 | Minimum possible largest increase / decrease, µV, approx. |
|---|---|---:|---:|---:|
| Reg-2.3 | 8→10 | 3–9 | 1–7 | 35.1 / 39.8 |
| Reg-2.3 | 10→12 | 2–7 | 3–8 | 30.1 / 37.7 |
| Reg-2.3 | 8→12 | 2–9 | 1–8 | 57.9 / 8.3 |
| Vit_D-15 | 8→10 | 1–9 | 1–9 | 34.1 / 34.0 |
| Vit_D-15 | 10→12 | 2–7 | 3–8 | 20.3 / 127.0 |
| Vit_D-15 | 8→12 | 2–7 | 3–8 | 20.2 / 94.5 |

Each limit is separate. The most extreme counts and magnitudes need not coexist. [All 120 rows](limits.csv) include a [second reading](../../../errors/centres.csv), 0–4 pixels and illustrative margins of 25 and 50 µV. Both readings at two pixels require changes ≥25 µV in each direction in each adjacent Reg-2.3 interval. The 8→12 decline in that series loses its guarantee at four pixels.

**Exploratory three-visit check.** In Vit_D-15 the top week-10 change exceeds *every* week-8 and week-12 change by at least 4.86 and 116.49 µV respectively under either two-pixel reading. The bottom change lies at least 33.95 and 15.42 µV below both sets. One eye therefore rises then falls, and another falls then rises. The two extreme markers can be fellow eyes of one mouse while retaining the displayed SEM within two pixels. The simple peak argument fails at three pixels and the trough argument at four. These are changes in the measured signal. No evidence here separates tissue response from optical or technical variation.

**Why the unit matters.** [Explicit hypothetical assignments](check.py) make **all five mouse averages** rise from 8→10 and fall from 10→12 in both displays. All five also follow their own 8→12 group direction. Reversing just the five hypothetical mouse labels at week 10 gives mixed mouse directions on both adjacent intervals with the same plots. The constructions pair both eyes at all three visits, align weeks 8 and 12 with the [printed means](../../../mouse/means.csv) by moving each dot less than a pixel, and leave the week-10 mean at the plotted estimate. All six mean ± SEM cap discrepancies stay below two pixels. These are existence proofs only.

**What could break the result?** With only nine unknown common eyes the count floor for any one direction becomes max(0, floor − 1) under the marker model. Complete any nine matches to ten, or remove one qualifying match from a minimizing assignment. Thus the bidirectional guarantee can disappear even with one lost link, for example at 8→10 in either series. Unbounded trace error also defeats the inference. An additional absolute reading error of e µV per visit reduces an interval magnitude guarantee by 2e. Marker allowances do not certify trace quality or supply the missing eyes.

## Replay and decision

Run `python -B -S intervals.py` and `python -B -S check.py` here with Python 3.10+ and the standard library. Both verify the stored table offline. See [calculation and source checks](Methods.md) and the [post hoc plan](PLAN.md). The three-visit and mouse constructions extend the planned interval analysis.

**No [direct test](../../PLAN.md) changes status.** Q1 still lacks linked, distinct injury and inflammation readings. [Thickness](../../../thickness/README.md) alone cannot identify injury. Q2 lacks linked repeated fields with separate visibility records and independent masked assessments. Q3 requires original same-eye absolute amplitudes and compatible recording and quality metadata. Do not join markers to [fundus grades](../../Shayan.md) by rank or horizontal position. Reopen this candidate if an eye-level table with those keys becomes available.
