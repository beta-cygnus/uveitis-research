# Which traces could a thickness screen leave out?

**Keep the electrical records for eyes with apparently small thickness changes.** In the first Shayan series, a rule that sets aside week-12 thickness changes within 5 µm of baseline would omit at least **two of ten eyes** with a negative plotted dark b-wave change at both weeks 8 and 12. Interpreting that change against each eye’s own starting value requires its own reference. The [baseline check](reference/README.md) shows why this matters. At least one of the omitted eyes is down by about 52 µV or more at **both** visits. These are conditional lower bounds on changes in a recorded signal. They identify no animal and do not establish loss of retinal tissue.

This is a new [selection question](../PLAN.md) using the [OCT readings](../../../thickness/README.md) and [dark b-wave measurements](../../leads/shayan/README.md) from [Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312), Figures [3B](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/347eed709d79/nihms-2223742-f0003.webp) and [4B](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp). The [source review](../../Shayan.md) supports an intended common roster. Assume one marker per eye in each electrical plot, own-eye references at week 0, comparable measurements, and ten common eyes from five mice in each display. Each identified thickness position must represent a distinct eye in that roster. Unresolved thickness slots may take **any** value. Laterality cannot be recovered.

## What changes the result?

The table gives conservative floors across two coordinate readings. Counts refer to the first display (Reg-2.3). A two-pixel allowance moves each axis tick and marker by up to two source pixels. The 5 µm band and voltage margins are illustrative. They are not instrument precision, a statistical interval, or a clinical definition of normal.

| Allowance | Definitely in band at week 12 | Below baseline at weeks 8 and 12 | Omitted with both deficits | Omitted with both deficits ≥50 µV | Omitted with deficits at 8, 10 and 12 |
|---|---:|---:|---:|---:|---:|
| 0 px | 5 | 7 | 2 | 1 | 2 |
| 2 px | 5 | 7 | 2 | 1 | 1 |
| 3 px | 4 | 7 | 1 | 0 | 0 |
| 4 px | 4 | 7 | 1 | 0 | 0 |

* **Arithmetic.** At two pixels, nine of ten have a negative electrical change at week 8 and eight at week 12. At least seven have both. If five or more are in the band, at least two of those seven must fall inside. If the true count with both deficits exceeds seven, at most five are outside, so the omitted fraction among all persistent deficits is at least 2/7 (about 29%). Two eyes can belong to one animal. Any set of five omitted eyes would have the same two-eye lower bound when seven have persistent deficits. This proves the cost of omission. It cannot rank thickness against another selection rule.
* **Magnitude.** Require a 50 µV loss and the counts are nine and seven. Their intersection with five in-band records is at least one. At two pixels the fifth smallest lower bound among the 20 signed losses is 52.84 µV rounded down. At most four of five in-band eyes can use a less severe value at either visit. At four pixels the corresponding fourth-smallest bound falls to 7.69 µV. The weaker claim across all three dates reaches just 4.71 µV at two pixels and disappears at three. Additional error on a plotted change subtracts directly from those guarantees. An uncertainty of e on each absolute measurement can cost 2e per change.
* **Missing link.** If one supported eye link is untrustworthy, discard one from each positive count floor, to zero at minimum. The two-eye result becomes one and the 50 µV guarantee disappears. With different underlying populations the reasoning fails.
* **What cannot be concluded.** In the second display (Vit_D-15) these floors are zero. In both displays the interval analysis cannot guarantee even one eye with a movement **toward** baseline thickness and persistent deficits, or movement toward baseline and **further** electrical loss from week 8 to week 12. Being near baseline is a different test from getting closer. No intervention comparison follows.

## Reproduce

Run `python -B -S select_eyes.py` and `python -B -S check.py` here. [Results](omissions.csv) cover both displays, two marker sets, five pixel allowances, bands 3–6 µm, two visit sets and three loss thresholds. The [second OCT reading](../../../thickqa/dots.csv) and [second ERG reading](../../../errors/centres.csv) use the same tick calibration as the first. Endpoints enumerate all tick and marker corners. Counts are inclusive at positive margins and strict at zero. Relaxing each value to its own interval gives outer bounds. Shared calibration, pair summaries and actual measurement quality can restrict them further.

For each requirement, count definite and possible memberships. With no joins, k requirements imply at least max(0, sum of definite counts − 10(k−1)) joint records and at most the smallest possible count. For directional comparisons the script matches ordered endpoints. For a common loss threshold, sort all visit-specific lower bounds together and read the m-th smallest, where m is the definite band count. At most m−1 values can be smaller. Zero in the magnitude column means that no strictly positive guarantee was established. A blank fraction means there is no positive lower count for persistent deficits. The closer and further-loss columns use weeks 8 and 12 regardless of the persistence window.

For the archive, retain the actual side, visit, absolute voltage, field, tissue grade and trace verdict. This check cannot distinguish a recording effect from disease. See [shared trough](../shayan/README.md) and [required external evidence](../../PLAN.md).
