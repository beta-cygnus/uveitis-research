# Why does week 10 switch between two and three pixels?

**One previously impossible pair becomes feasible at about 2.203 pixels.** In the [week-10 omission model](Sharp.md), this is the first common allowance at which removing one unidentified mouse from each group can make the dark-minus-light contrast negative. It is a property of the chart model. The [1,600 × 1,708 figure](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/daab/13842756/2dd9096fc0f7/nihms-2223742-f0004.webp) cannot establish subpixel precision or tell us which dots actually belonged together.

Keep all [assumptions](README.md), including five bilateral means for the original SEM, ten markers per group, independent endpoint calibration between panels, common axes within each panel and the same closed radius e on ticks, dots and caps. The result is conditional on the transcribed rows. We use downward pixel coordinates, so the two **largest row numbers** are the two lowest dots on the page.

## Excluding every other choice

First allow **2.203** pixels, slightly more than the threshold. Except for removing rows 1219 and 1243 from dark Reg, the retained Reg mean is greater than 1173.28. The retained dark Vit mean is less than 1164.39 for any omission. Here is a check of the inequalities using the [same SEM decomposition](Sharp.md), with m the retained mean and μ the original mean.

* In dark Reg, only removing 1194 and 1243 now needs checking. Every other alternative has retained mean at least 1173.672. For that pair, the removed mean is at most 1218.5 + e and some retained bilateral average is at least 1187.5 − e. Writing a = 1175 − e, the cap implies m ≥ a. If m ≤ 1173.28, equalizing the other three retained means and applying S ≤ μ − a requires
  `(1187.5 − e − m)² / 15 ≤ (m − a)(0.6m + 0.4(1218.5 + e) − a)`.
  This fails even at the largest m, where the left side is smallest and the right largest.
* For dark Vit, only removing 1071 and 1083 can give m over 1161.703. That leaves a retained pair at or below 1149 + e. The caps require
  `(m − 1149 − e)² / 15 + (m − 1146.5)² ≤ (16 + e)²`
  at high m. This fails already at 1164.39.
* The light gap is at most 21.25 + 2e rows. Even using the most adverse spans, these bounds leave more than +0.068 µV. Smaller allowances cannot add new assignments.

## When the final Reg pair becomes feasible

Remove 1219 and 1243. Their mean d is at least 1231 − e. In every partition of the other eight markers, the lowest two retained pair means average at most L = 1170 + e. At fixed m = (5μ − d)/4, the four retained squared deviations therefore sum to at least 4 times the square of the positive part of m − L. With [x]₊ = max(x,0),

```
S ≥ norm((d − μ)/4, [5μ − d − 4L]₊ / (4√5)).
```

The caps require S + |μ − 1184| ≤ 9 + e. Replacing μ by 1184 inside the Euclidean norm changes it by at most √6/4 times |μ − 1184|. The resulting norm is thus at most 9 + e. It increases with d in this range, since d − 1184 exceeds [5920 − d − 4L]₊/5. Substitute the smallest d. For 0 ≤ e ≤ 2.203 this gives

```
(47 − e)² / 16 + (9 − 3e)² / 80 ≤ (9 + e)²
33e² + 982e − 2323 ≥ 0.
```

The positive root lies between 2.20255481 and 2.20255482. Below it this last pair is impossible.

**Attainment.** At the root take d = 1231 − e, and pair the retained markers from opposite ends of their sorted order. Move the nominal pair means 1175, 1173, 1170, 1170 to two copies of 1174.5 − e/2 and two of 1170 + e. The five means average 1184 and the SEM is exactly 9 + e. Each dot stays within its allowance. The [checker](radius.py) gives fixed feasible assignments for the other three bars throughout the root bracket. With two-pixel tick shifts they give a contrast below −0.45 µV. A new admissible pairing can change the sign without a continuous drift through zero for the old pairing.

Run `python -B -S radius.py` here. The fractions check the chart constraints and root bracket. These decimals distinguish two mathematical cases, without assigning a probability to either or claiming an observed omission.
