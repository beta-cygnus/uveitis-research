# Can a change in view cross a scar-area boundary?

**Yes, in a constructed example.** With 28% scarred area in a fixed field set, obscuring 5% of that area domain entirely over scars puts the measured fraction below 25%. Spreading the same loss proportionally leaves it above 25%. Repeated coverage can also cross the boundary in completely clear views. These are deterministic examples. They neither assign grades nor establish that visibility explains any mouse's course.

**Archive decision.** Check that the same retinal region and weighting were used before interpreting a higher percentage. If counts of visible scar and unreadable area already exist, test whether a constant area fraction is still compatible. If only grades or changing fields survive, the calculation cannot adjudicate the change. A V score alone supplies none of these areas.

## What was actually measured?

[Shome et al., §§2.3, 2.3.4, 3.1.4, Table 1 and Figure 5](https://www.mdpi.com/2227-9059/11/7/2022) describe weekly sets of five fundus views per eye. An unmasked assessor was checked by a masked observer. Scar-like areas were summed over fields and divided by the summed eye areas in those images. The authors discuss overlapping coverage. They do not specify a measured unreadable-area correction.

* Grade 2 combines three to five scars and a 10–25% area band. Grade 3 uses large scars and 25–50%. **Exactly 25% belongs to both printed bands.** We require a strict move from one side to the other. Contact with a boundary is flagged separately.
* The stated grade 1 rule allows more than ten linear lesions or one to two small scars covering **over** 10%. This overlaps the grade 2 range. Treating 10% as a clean dividing line would silently change the rubric. Scar counts can change as lesions merge.
* Grade 4 includes a greater-than-50% area criterion and the caption also allows atrophy. The study reports no structural grade 4. We include 50% as a hypothetical comparison only. Exactly 50% does not meet the greater-than rule.
* We use the **structural** column only. We omit scar counts, size descriptors, linear lesions, atrophy and alternative grading scales. The same change in area can leave an expert grade unchanged. There is no mapping here to missed grade points, ERG or vitreous inflammation.

## When only visibility changes

Let p be the fraction in the fully readable field set, h the fraction unreadable at the earlier visit and x the fraction both scarred and hidden. Use fractions of the same nominal domain throughout. Assume perfect detection on readable area, no false additions, no change in anatomy, and a later fully readable view.

The earlier measured fraction is **p − x** if all field area remains in the denominator, or **(p − x)/(1 − h)** if the denominator is limited to readable area. Both are hypothetical bookkeeping rules. In particular, the first does not establish that an unreadable pixel is healthy.

| Fixed p = 28%, masked h = 5% | Hidden scar as % of domain | Whole denominator | Readable denominator |
|---|---:|---:|---:|
| Mask falls over scars as far as possible | 5 | 23.00% | 24.21% |
| Proportional coverage | 1.4 | 26.60% | 28.00% |
| Mask avoids scars as far as possible | 0 | 28.00% | 29.47% |

The three choices are x = min(h,p), hp and max(0,h+p−1). They bracket selective obstruction with a dispersed reference. An actual spatial cluster can hide either scar or background. Nothing identifies which applies. Omitting obscured background can even **reverse direction**. At p = 24%, hiding 5% solely over background yields 25.26% of readable area, falling to 24% as the view clears.

For p above boundary t, a strict rise on clearing under maximal scar masking requires h > p−t with the whole denominator, or h > (p−t)/(1−t) with the readable denominator. Under proportional masking the corresponding condition is h > (p−t)/p with the whole denominator. The readable fraction then stays constant. For p = 28% and t = 25%, the three finite thresholds are 3%, 4% and approximately 10.71%. For p below t, avoiding scars can give a strict fall on clearing with the readable denominator if h > 1−p/t.

## When coverage changes

On a common equal-area domain, the summed ratio weights each unit by the number of images containing it. Overlap cancels exactly when average multiplicity over scars equals average multiplicity overall, for a positive scar fraction. A stable total overlap alone is insufficient.

In [eleven constructed layouts](overlap.csv), five equal fields of 22 units together cover 100 distinct units, of which ten appear twice. The very same 24 units are scarred in each layout. If three repeated units are scarred the summed result is 27/110 = **24.55%**. When four are scarred it becomes 28/110 = **25.45%**. The unique fraction remains 24%. The layouts are counting examples, without a camera model or a claim that the study's overlaps changed.

## Try two archived summaries

Run here using Python 3.10+ and the standard library.

```sh
python -B fields.py --compare 23,5,100 28,0,100
python -B fields.py
python -B test_fields.py
```

Each triple is **visible scar units, unreadable units, total nominal units** in a common fixed footprint with unchanged weights. Use disjoint first and second counts, both within the total. Use unsigned integers of up to 12 digits each and total > 0. No filenames or identifiers are needed. Prefer registered, deduplicated equal-area counts. If using stable repeated fields, the result applies only to that weighted domain. A fully obscured domain gives the uninformative interval [0%,100%].

The possible full fraction ranges from visible scar / total to (visible scar + unreadable) / total. The fictional command returns [23%,28%] and [28%,28%]. Their sole common fraction is 28%, requiring every hidden unit at visit one to be scarred. An empty intersection rules out a constant area fraction **only under the stated measurement assumptions**. Check field registration, weights and annotation variability before interpreting a discrepancy. A nonempty intersection does not ensure spatial agreement of the actual visible regions.

The second command verifies [masking.csv](masking.csv), [limits.csv](limits.csv) and [overlap.csv](overlap.csv) without writes. Only `--write` regenerates them. In the masking table, rise and fall run from the partial to the clear view. In the limits table, finite entries are strict lower thresholds for masked percentage and can lie outside the displayed scenario grid. Calculations use exact fractions before rounding percentages for display. Tests check all small mask placements, inverse bounds, thresholds and coverage counts. See [the pre-calculation plan](PLAN.md).

## Why this remains a sensitivity check

I found no usable public animal comparison isolating changed visibility or photography at fixed anatomy with paired expert structural grades in this targeted screen.

* [Bristol's serial murine archive](https://data.bris.ac.uk/data/dataset/ypfrg4sz8jwi2ehjqjubbq526) identifies eyes and visits in OCT volumes. I could not verify corresponding alternate graded fundus fields. [Bradley et al., Table 1](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2021.630022/full#T1) encode lost visibility separately at score 5, using a different rubric. The percentages above cannot be transferred to that scale.
* [Shome et al.](https://doi.org/10.3390/biomedicines11072022) show bilateral weekly score totals. The listed supplement is a reporting checklist. [Dušek et al.](https://www.mdpi.com/2073-4409/10/1/23) used central fundus views and expert consensus, without a verified second quality-conditioned read of the same fields.
* [Mouse fundus classification](https://pmc.ncbi.nlm.nih.gov/articles/PMC7718814/) describes an external set with changes in quality, angle and field of view across facilities. Its whole-image classes do not identify within-eye area losses. [Chen et al.](https://doi.org/10.1371/journal.pone.0063904) document impaired OCT layer resolution at peak disease, a different endpoint. [Zhang et al.](https://doi.org/10.1002/jbio.70301) report related mouse imaging data available by request.

A useful existing record would contain alternate views of the same eye at one visit, comparable footprints, gradability masks and separate masked readings. Until such data are linked, these examples supply no empirical frequency or bound on missed grades.
