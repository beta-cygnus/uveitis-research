# Independent check of the published amplitude bars

Use the original TIFF from [PLOS Figure 7](https://doi.org/10.1371/journal.pone.0227524.g007). With Python and Pillow, run `python -B reading.py g007.tif` in this folder. The script checks the file hash. It reads the pre and follow-up bars in the top row only. No source image is included.

The [caption and surrounding Results](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0227524#pone-0227524-g007) disagree on timing. The plot and caption use week 3. The sentence immediately before the figure uses week 4. The caption describes SDs, a common cohort and N = 8. This does not establish eight same-side eye pairs or how bilateral readings were aggregated.

## PBS, dark b-wave

Rows count down from zero. Each parenthesis gives the bar and upper SD cap rows. The 400 and 0 µV tick centers are 88.5 and 566.5 px. Multiply a pixel height by 400/478. The six-pixel stroke convention puts the filled bar center 2.5 px below its first dark row. Changing the grayscale cutoff from 128 to 92 or 164 moves each recovered row by at most one pixel.

| dB | Earlier rows | Later rows | Earlier mean ± SD, µV | Later mean ± SD, µV | Fall in displayed means | ±3 px test |
|---:|---:|---:|---:|---:|---:|---:|
| −20 | (373.5, 341.5) | (424.5, 386.5) | 161.5 ± 26.8 | 118.8 ± 31.8 | 26.4% | 23.3–29.6% |
| −10 | (316.5, 255.5) | (411.5, 376.5) | 209.2 ± 51.0 | 129.7 ± 29.3 | 38.0% | 35.6–40.4% |
| 0 | (194.5, 137.5) | (360.5, 325.5) | 311.3 ± 47.7 | 172.4 ± 29.3 | 44.6% | 43.0–46.3% |

The intervals move both means and the shared zero independently by up to three pixels, with endpoints rounded outwards. The common scale cancels. These are reading sensitivities only. At these three settings the displayed group means do not reproduce the 50–60% decline described across intensities.

## Could averaging individual percentage falls explain the difference?

Assume a common set of equally weighted observations with earlier amplitude X > 0 and later amplitude Y ≥ 0. Let x,y be their arithmetic means and a,b the reported SDs. The Cauchy–Schwarz inequality applied to √(Y/X) and √(XY) gives

    E(Y/X) ≥ y²/E(XY) ≥ y²/(xy + ab).

The last inequality uses the covariance bound. It covers both sample and population SD conventions. Each mean and SD can move by at most six pixels in the ±3 px test. In raw pixel-height units, use x+6, y−6, a+6 and b+6 in the rightmost expression. The lower bound increases with y and decreases with x, a and b, so this relaxation is conservative. Even these upper bounds on the mean individual fall are **35.7%, 45.8% and 48.9%**, rounded up. Different units, signs, weights, subsets or amplitudes outside the graphical assumptions can invalidate this comparison. The actual individual changes remain unknown.

## Count sensitivity

For a further conditional check take eight matched observations and sample SDs. For D = tX − Y with d = tx − y > 0, the sum of positive D values is at least 8d. If k terms are positive, its square is at most k times the sum of all squared D values, at most k[8d² + 7(ta+b)²]. Round the resulting lower bound on k up. At the unrounded bar centers this gives 4, 5, 7 for t = 1 and 1, 2, 5 for t = 0.8, in increasing order of intensity. Strict positivity for t = 0.8 means a fall exceeding 20% when X > 0.

With ±3 px variation on the shared zero, two bar rows and two cap rows, the corresponding guaranteed counts weaken to **3, 4, 6** and **1, 2, 5**. For each strength, minimize d/(ta+b) over the 32 corners. Both numerator and denominator are affine in the five rows, the denominator stays positive and the ratio is monotone or constant along each coordinate. The common scale cancels. These are separate lower bounds. They cannot be summed across strengths or used to identify animals.
