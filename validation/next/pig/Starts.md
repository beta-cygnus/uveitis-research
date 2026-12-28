# Does the step comparison use the same opportunities?

**Match starting steps before comparing the direction of an index error.** The [original screens](screens.csv) use every eligible neighbor. Higher substitutions start one step earlier than lower substitutions. Their baseline sets differ even when row counts match. This post hoc check retains only starts with both neighbors available. Each cell gives **flagged rows (distinct right eyes)** using a recorded b-wave fall of at least 20%. Rows within an eye repeat that animal.

| Profile retained at both visits | Common starts | Eyes | Rows per column | One lower | Matched | One higher |
|---|---|---:|---:|---:|---:|---:|
| All six, printed | 2–5 | 12 | 48 | 27 (11) | 6 (3) | 6 (4) |
| 2–6, resolved | 3–5 | 9 | 27 | 14 (9) | 4 (2) | 6 (4) |
| Same nine eyes | 4–5 | 9 | 18 | 5 (5) | 3 (2) | 6 (4) |
| 3–6, resolved | 4–5 | 11 | 22 | 6 (6) | 3 (2) | 6 (4) |

In the same nine eyes, starting step 3 contributes nine lower-neighbor flags and no higher-neighbor flags. Removing this start alone reverses the row comparison. In the 11-eye subset, step 4 gives 6 versus 4, step 5 gives 0 versus 2. The totals tie on rows while the numbers of affected eyes differ. With the [assumed strength order](shape.py), consecutive ratios alternate between 3 and 10/3. One of the two alternatives at every common start is outside the fitted input ratio range 1/3–3. These index errors cannot identify the direction or amplitude of an optical change.

**An added flag need not flag a new eye.** In the original six-step printed higher-neighbor comparison, three eyes gain a flag at some step. All three already had a flag at another starting step. Zero previously unflagged eyes enter the flagged set. Use a difference of sets of eye identifiers if the decision is which eyes to review.

## The three terminal matches

The [tissue table](histology.csv) and [reports](printed.csv) share only three longitudinal right eyes. The other six tissue rows are left eyes. Each of the three has a small N–a separation at dark step 1 in at least one visit, with both a–b separations above the [two-quantum cutoff](audit/README.md).

| OD | Terminal atrophy / retinal cells | DA1 change | DA2–6 direction | Light-adapted single / 30 Hz change |
|---|---|---:|---|---:|
| B416 | 2 / 2 | −62.4% | All increased | +30.7% / +1.5% |
| B417 | 0 / 0 | −1.7% | All increased | +33.5% / +34.1% |
| B426 | 0 / 0 | −58.9% | Four increases, step 4 decreased | −28.4% / −20.6% |

The large DA1 declines occur with and without those terminal findings. They provide no estimate of retinal progression or sensitivity to tissue change. Keep side, condition, strength and marker warnings together. [Source and limits](Source.md).

Run `python -B -S check_light.py` here. The offline cross-check starts from printed fields, marker offsets and terminal grades. It checks all four derived tables and the handoff counts. Fit columns are checked against [fits.csv](fits.csv), with the separate mathematical verification in [check.py](check.py).
