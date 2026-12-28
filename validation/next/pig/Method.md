# How the paired profiles are tested

The [question](PLAN.md) is whether the archive is compatible with a restricted measurement explanation. Each eye has its own response functions. No outcomes are pooled across animals. The source tables, units, timing and marker conventions are documented in the [source note](Source.md) and [trace review](audit/README.md). Files are [derived from CC BY 4.0 sources](https://doi.org/10.5281/zenodo.15130305). No clinical thresholds or disease parameters were estimated.

## Feasibility calculation

Let x be a nominal step and y a positive measured magnitude. At the earlier visit the proposed value is f(x). Later it is g f(qx). The input ratio q and vertical scale g must be positive. A tolerance e between zero and one places the true **f** at the effective input in the interval

`[ y / (g^v (1 + e)), y / (g^v (1 − e)) ]`, where v = 0 earlier and v = 1 later.

For a proposed peak position, arrange all effective inputs in order. Up to the peak, f must be nondecreasing. After it, f must be nonincreasing. A peak between samples can be placed at a larger neighboring sample without changing the fitted samples. This formulation does not model phase, waveform, physiology or tissue location.

1. For every required inequality fᵢ ≤ fⱼ, the lower end at i cannot exceed the upper end at j. Include the whole partial order, both sides up to the peak, and both directions for equal inputs. These constraints suffice. At each point take the largest lower bound of all points constrained below it, including itself. The result lies inside the upper bound and satisfies each required inequality.
2. Put C = (1+e)/(1−e). Take the largest ratio yᵢ/yⱼ over required pairs within the same visit (M, including one), from later to earlier (L) and from earlier to later (U). Empty cross-visit sets contribute zero. The constraints are M ≤ C, g ≥ L/C and g ≤ C/U, with no upper restriction if U is zero.
3. With g = 1 the least C is max(M,L,U). With g free its square is max(M²,LU). To share one gain across two waves, combine their largest M, L and U before taking that maximum. For distinct gains at one q, take the larger of their two minimum C values. The a-wave magnitude in the [joint extension](Extension.md) uses the last merged input as its peak. Both waves must pass at the **same q**.
4. The order changes only at ratios of nominal inputs. Test those exact boundaries and one interior point per intervening interval, for each permitted direction. Minimize across peak locations and q. Convert C back by e = (C−1)/(C+1). All primary feasibility decisions use rational numbers before rounding. Predictions in [examples.csv](examples.csv) are rounded examples at that minimum. The gain and input ratio are possible values, not estimates.

The [independent solver](check.py) uses the smallest single-peaked upper envelope of the lower bounds, without choosing a peak. [Two short impossibility proofs](Proof.md) give examples by hand. An incompatible single-visit profile matters independently of any change. At 10%, B426's baseline b series already fails the six-step single-peak condition, requiring about 10.66% for that visit alone. Failure to fit the pair cannot then diagnose a change between visits.

## Replay the compact data

From this directory, Python 3.10+ and the standard library suffice.

```sh
python -B -S extract.py
python -B -S paper.py
python -B -S audit/geometry.py
python -B -S shape.py
python -B -S check.py
python -B -S joint.py
python -B -S joint_check.py
python -B -S light.py
python -B -S check_light.py
python -B -S reference/reference.py
```

The two pairs of fitting scripts verify 288 one-wave and 132 two-wave minima and 2,100 tolerance decisions. The substitution check recomputes matched denominators, all four change tables, reported steps and joined eyes. [Field definitions and source checks](Source.md) explain optional raw replay.

## Interpreting the files

* [reports.csv](reports.csv) contains 72 file identifiers, including the display scale and any extra side label. [printed.csv](printed.csv) has 288 rows, 6 per dark and 2 per light report. The keys are animal, side, visit, adaptation and step, checked against dates. The printed b column in the flicker row is kept distinct from the single-flash response.
* [changes.csv](changes.csv) contains matched values and relative changes for the 12 right eyes. Blank terminal grades mean no matching tissue entry. The review flags distinguish a reversal or out-of-order marker from the stricter test that also counts small reference separations. Neither is a trace acceptance verdict.
* [shifted.csv](shifted.csv) deliberately pairs a different later step. [screens.csv](screens.csv) gives counts by comparison and distinct eye, over all available steps for each direction. An added flag in an eye means an extra flagged **step**, possibly in an eye with a previous flag at another step. [Matched opportunities](Starts.md) remove unequal sets of starting steps.
* [animal.csv](animal.csv) reports which right eyes satisfy each condition across steps, including fit indicators at 10%. [fits.csv](fits.csv) and [joint.csv](joint.csv) contain minimum percentage tolerances and binary indicators for 0, 5, 10, 20 and 30%. One means a feasible model. A zero means that particular model failed.
