# Check a background-by-cohort interaction

Open [Waves.html](../../../Waves.html) locally and select **Two backgrounds**. Use it only for two comparable visits when both cohorts are represented in both backgrounds. The [Bristol motivation](bristol/Decision.md) and [evaluation plan](BackgroundPlan.md) explain why this is a separate question. There is no evidence that the Bristol project holds these four groups or accepted ERG records. The examples here are fictional.

## What changes in the three illustrations?

Cohort 1 has the same peak changes in each example, −10 µV in background A and −30 µV in background B. Its between-background contrast is always −20 µV. The interaction cannot be recovered from those two numbers. Set G = 1 and U = 0.

| Choice in the worksheet | Change in A0 | Change in B0 | Interaction in peak change |
|---|---:|---:|---:|
| Equal contrasts | 0 µV | −20 µV | 0 µV |
| Negative interaction | 0 µV | 0 µV | −20 µV |
| Positive interaction | 0 µV | −40 µV | +20 µV |

The contrast is `(ΔB1 − ΔB0) − (ΔA1 − ΔA0)`. Each Δ means later minus earlier. This is a difference between two within-background comparisons, at the scale of the reported amplitudes. The sign depends on this ordering. Swapping either label pair reverses the sign while leaving the feasibility test unchanged.

With G = 1.10 and an allowance of 2.16 µV per eye, a separate gain in each cell allows zero corrected interactions in the positive example. It does not in the negative example. Their [exact thresholds](bristol/Interaction.md) are 2.14791 and 2.17788 µV to five decimal places. They are mathematical checks only.

## Work with one archive

Use anonymous codes, a prespecified comparison, the original roster, a single common stimulus, the same two visits, identical units and paired accepted traces. Retain rejection and missingness logs separately. The eligibility and amplitude definitions are the same as in [Individual eyes](Eyes.md). A cell is a statistical group. Its code combines background A or B with cohort 0 or 1. Each animal belongs to just one cell. The 0 and 1 in the **column names** refer instead to the earlier and later visits.

```csv
cell,animal,eye,a0,b0,a1,b1
A0,M1,L,100,300,100,300
A1,M2,L,100,300,100,290
B0,M3,L,100,300,100,280
B1,M4,L,100,300,100,270
```

Choose **Clear table**, paste the complete table including the header, set G and U, then run **Test the interaction**. The worksheet refuses an absent cell, repeated eye or shared animal across cells. It cannot verify that an included comparison is suitable. Stop if a group is missing, stimuli differ, accepted waveforms cannot be reconciled, or the original weighting is incompatible. A source providing only two trajectories cannot fill the missing comparisons. A cross-over or within-animal cohort design requires its own analysis.

## Which grouping is defensible?

The calculation asks whether the corrected interaction can equal zero simultaneously for the a and b changes. It uses the [same signed support calculation](Eyes.md) with cell coefficients +1, −1, −1, +1 in the order A0, A1, B0, B1. Each cell first averages eyes within animal and then animals equally. An eye's shift is shared across both amplitudes. There are six alternatives for sharing gain.

* One gain across all records assumes a common scale.
* One per background gives A0 and A1 the same scale, and B0 and B1 the same scale. One per cohort pairs A0 with B0 and A1 with B1. Either condition can pass while the other fails. Check both examples at G = 1.25.
* One per cell, per animal or per eye permits progressively more variation. Check which arrangement could follow from archived session, channel and calibration records. These are scenarios. Assignment to a biological group does not itself justify a technical grouping.

The [independent exact solver](crosscheck/README.md) verifies six decisions for every one of 24 small datasets by a different method. A measured interaction is descriptive. This analysis does not test significance, resolve selection bias, infer inflammatory damage, establish a causal effect or recommend treatment. Its purpose is to decide which statements need qualification or a review against the original traces.
