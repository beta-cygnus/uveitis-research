# How much optical loss could mimic a smaller ERG?

**An amplitude difference alone cannot separate optical loss from retinal change.** In one recorded equine eye, a 22.5% smaller early b-wave could be reproduced by effective light losses ranging from about 22% to 74% in three illustrative rising-response scenarios. No transmission was measured. The numbers describe what each assumption requires. They cannot correct the original measurements.

**Useful check for an archive.** If effective light truly improved or stayed constant and the response was on a rising branch, fixed retinal responsiveness would predict no fall in amplitude. An apparent 20% fall would then require at least 11.1% opposite-direction recording error per reading in the symmetric worst case. The direction of a vitreous grade alone does not establish the direction of effective light. Without comparable recordings and independent bounds on these quantities, stop at sensitivity analysis.

## An actual repeat and an illustrative threshold

[Eckenweiler, LMU Munich, 2008, §4.5, Table 54](https://edoc.ub.uni-muenchen.de/8806/1/Eckenweiler_Judith.pdf#page=120) reports one eye with b-wave amplitudes of 23.8, 30.7 and 36.1 as vitreous clouding cleared. The first two observations were two days apart. The third followed an intervening procedure. A possible match to one of the paired animals means this is not counted as an additional horse. Timing, retinal stability and technical comparability cannot be established fully. See [source review](../vet/README.md).

The second value was 29.0% higher than the first. With the later value as denominator the earlier value was 22.5% lower. For unit slope and zero measurement error, the table shows how much **less effective light** the smaller response would require with the retinal response curve held fixed.

| Smaller / reference amplitude | Weak input limit | Reference at half maximum | Reference at 90% maximum |
|---|---:|---:|---:|
| First / second, 23.8 / 30.7 | 22.5% | 36.7% | 74.4% |
| First / third, 23.8 / 36.1 | 34.1% | 50.8% | 83.8% |
| Fictional threshold, 0.80 | 20.0% | 33.3% | 71.4% |

At half maximum, allowing ±5% per reading changes the first comparison to **25.0–46.0%** light loss. A bound of ±12.66% per reading is approximately enough to explain the difference at unchanged light. These are deliberately worst-case errors. A common multiplicative gain cancels.

## One curve must explain more than one point

[Eckenweiler §4.2, tables 13 through 39](https://edoc.ub.uni-muenchen.de/8806/1/Eckenweiler_Judith.pdf#page=96) gives affected and fellow-eye measurements at three ordered strengths per animal. For each of seven paired profiles we ask whether the same rising curve in both eyes and a **single** optical factor can accommodate all six printed b-wave amplitudes. We permit arbitrary ordered effective strengths, a generous relaxation that avoids imposing exact spacings on the printed labels.

| Allowed deviation in each amplitude | Profiles compatible in this model |
|---|---|
| Up to 5% | I, VI |
| Up to 10% | I, IV, VI |
| Up to 20% | I, II, IV, V, VI, VII |

A failure can originate in the *reference* eye. For VII the last two reference amplitudes drop from 166 to 118 as the nominal strength increases. Reconciling even that pair with a rising curve requires a deviation of at least (166−118)/(166+118) = 16.9% per reading. For III the first affected/reference ratio exceeds 1 and the second is about 0.50. The order constraint alone requires about 23.1% deviation. These are model checks in selected observations. Fellow eyes need not share a response curve, and no paired direction establishes tissue damage.

## Where the simple model breaks

* The rising [Naka–Rushton form](https://doi.org/10.1007/s10633-019-09687-6) is motivated by dark-adapted ERG analysis. The horse profiles were light-adapted. In seven healthy adults, [Hamilton et al.](https://doi.org/10.1016/j.visres.2007.04.020) observed a photopic b-wave peak followed by a decline. A fictional curve consisting of x/(1+x) plus exp(−2 log² x) gives a **27.7% larger** response when effective input falls from 4 to 2. This illustrates a possible sign reversal without fitting human or horse data.
* Scatter can redistribute light. A [controlled multifocal study](https://pubmed.ncbi.nlm.nih.gov/12477012/) found lower central but higher peripheral responses. [Canine cataract data](https://doi.org/10.1111/vop.13001) also show associations differed across ERG components. A single attenuation factor ignores spectral effects, changes in background adaptation, pupil differences, electrode factors and additive noise floors.
* In a [human single-flash study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5074709/), the ratio of mean b-waves was 390.1/415.3, about 6.1% lower in mature cataract eyes. Yet 20 of 105 participants had higher amplitudes of both waves in the cataract eye. The ratio of means weights individual ratios by reference amplitude. Inverting it cannot identify individual transmission. None of these comparisons supplies a conversion from uveitis score to ERG change.

## Replay and custom sensitivity

Run here with Python 3.10+ and the standard library.

```sh
python -B optics.py
python -B test_optics.py
python -B optics.py --vet ../vet/ratios.csv
python -B optics.py --ratio 0.8 --saturation 0.5 --slope 1 --error 0.05 --max-loss 0.10
```

The last command is fictional. With effective light loss capped at 10%, the minimum recorded ratio is 0.857 at ±5% error. Changing `--error` to 0.10 lowers it to 0.775 and makes 0.80 compatible. Neither bound is an accepted tolerance. Enter a positive numerator/reference ratio below 10¹², saturation from 0 to below 1, slope 0.1–10, fractional error 0–0.9, and optionally a maximum fractional effective light loss 0–1. The numerator is assumed to receive equal or less effective light. Do not use a zero, noise-floor or unreadable amplitude as a ratio.

Only `--write` regenerates [serial.csv](serial.csv) and [profiles.csv](profiles.csv). The optional `--vet` checks all 21 b-wave ratios. The [plan](PLAN.md) gives the scope. [Model details](METHOD.md) explain the intervals and how to interpret the tables.
