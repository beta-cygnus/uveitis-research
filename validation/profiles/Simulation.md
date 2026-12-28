# A steady middle peak can hide opposite response changes

**Three pairs of ERG peaks at matched strengths can come from a 25% smaller response with more effective light, or a 40% larger response with less.** Both explanations match perfectly at all strengths. A convincing structural reread cannot by itself decide between them. This is a simulated identifiability problem, with no estimates from animals.

[Analysis plan](../leads/PLAN.md) · [Equations](Method.md) · [Continuous error limits](frontier/README.md) · [Local archive check](archive/README.md) · [Simulation code](simulate.py)

## Two explanations of exactly the same data

| Linear input | Earlier peak | Later peak | Recorded change |
|---:|---:|---:|---:|
| 0.1 | 42 | 57.75 | +37.5% |
| 1 | 231 | 231 | 0% |
| 10 | 420 | 330 | −21.43% |

The first explanation uses F(s) = 462 s/(1+s), with later values 0.75 F(2s). For the second, take a different curve G through the three earlier points. Also give G these values at effective inputs 0.05, 0.5 and 5 respectively, **41.25, 165 and 1650/7**. Multiplying the new values by 1.4 gives the same later peaks. Both curves increase, and each can have a [log-slope at most one](Slope.md). The response curve is stable *within* each explanation. The underlying shapes differ between them.

At zero error, allowing input factors from 0.5 to 2, the [order-only solver](profile_bounds.py) permits response scales from **0.55 to 0.7857** or **1.375 to 1.4286** (rounded). Reporting only the outer limits would erroneously include 1. With up to 5% error per peak the two ranges become approximately 0.498–0.868 and 1.244–1.579. For the displayed readings, a 12% allowance first admits scale 1. Restricting the input factor to [1, 2] removes the entire upper range at 5%. Such a restriction needs independent justification. Even a real change in scale can be technical or reversible.

### How much could clearing conceal?

For the first explanation with a general input multiplier q, the reference ratio is 1.5q/(1+q). At q = 1, 1.25, 1.5 and 2, the recorded middle peak falls by 25%, 16.67%, 10% and 0%, respectively, despite an identical 25% vertical loss. This isolates a possibility. Neither a vitreous grade nor a clearer fundus specifies q.

Take each of the six readings at −5%, 0 or +5% relative error. The following counts cover all **729** combinations per row, each fitted with a 5% allowance. The 20% decline rule is illustrative. Rows reuse the same grid. No frequencies in nature are implied.

| Generating q | Reference flags a decline | Highest peak flags a decline | Scale 1 excluded allowing q in [0.5, 2] | Scale 1 excluded allowing only [1, 2] |
|---:|---:|---:|---:|---:|
| 1 | 648 | 648 | 0 | 729 |
| 1.25 | 243 | 486 | 0 | 729 |
| 1.5 | 0 | 486 | 243 | 729 |
| 2 | 0 | 486 | 729 | 729 |

When both directions are allowed, none of those exclusions determines the direction of the scale change on this grid. Increasing the **fitting** tolerance to 10% while retaining the same q = 2, ±5% grid drops the last two counts to 486. Allowing all real-valued errors up to the same bound in both the generator and fitter is a different question. For q = 2 the [guarantee breaks at about 6.02%](frontier/README.md). The two endpoint peaks alone suffice for that guarantee in this family. Under an independently justified nondecreasing input constraint the highest peak alone has the same robust exclusion boundary. Extra strengths still check the assumed curve shape.

[All 112 signal scenarios](signal.csv) include exact values, a common error within each visit, errors varying by peak and unchanged-scale controls. The true scale is always admitted. No unchanged-scale control is falsely rejected when its generating assumptions are allowed. This is an internal consistency check.

## What the two readers actually share

Start with a selected set of apparent exceptions. All have a vitreous change 3 → 2, a recorded structural change 1 → 2 and a disc change 2 → 1. Vessel and tissue scores each stay at 1, so the recorded fundus sum stays 5. The [Bristol question](../../bridge/Bristol.md) motivates this constructed example. It does not assume an observed Bristol frequency or that the Auckland totals use the same scale.

* Half have a genuine change in the simulated structural category, from 1 to 2. The rest were already at 2 and one category was hidden on the earlier image. Every source sheet therefore reads the same. Treat a category change as a change in the modeled score, with no statement about onset of injury.
* A reader sees a rise with probability 3/4 in the first class and 1/2 in the second. With weight ρ the two masked readers share a single draw because they see the same information. Otherwise they draw independently. The probability of agreement on a rise is (1−ρ)p² + ρp. This models dependence from the image, without communication. Set ρ = 1/2.
* A field check records comparable coverage with probability 3/4 in the first class and 1/4 in the hidden class. The latter is a false pass. The other records have a partial earlier view. Initially assume that coverage assessment and reader agreement are independent given class.
* Give the two classes probabilities 3/4 and 1/4, respectively, of a 25% response-scale loss. All other scales equal one. This assignment is independent of coverage and votes given class. The technical check accepts half of the loss cases and three quarters of the rest. All later effective inputs are doubled. Neither structural class determines the ERG outcome.

### Exact enumeration through the archive tools

The [file replay](replay_joint.py) generates all 4,096 equally weighted combinations as temporary fictional one-eye units, runs the [single-strength report](../../window/README.md) and the [profile report](archive/README.md), then removes the example rows. The count is the size of an arithmetic enumeration, with no sample size calculation. Poor, absent, nonrecordable and different-endpoint examples are kept separate, 384 of each on the full roster.

| Requirement | Examples | Interpretation |
|---|---:|---|
| Same recorded grades | 4,096 | 2,048 have a previously hidden category |
| Two reader votes for a rise, ignoring coverage | 2,112 | 768 hidden, or 36.4% |
| Both votes plus field check | 1,200 | 192 hidden, or 16% |
| Also paired accepted ERG | 699 | 501 untested among the 1,200 |
| Also a 20% fall at the reference | 0 | A zero count hides a known scale loss |
| Instead use all three peaks, 5% tolerance | 402 of 699 exclude scale 1 | 297 still allow it. All 402 admit both directions if q can decrease |

Of those 402, **24** have a hidden category without a true structural change. Of the 1,536 with both a true category rise and a scale loss on the full fictional roster, 378 enter this last group, and 1,158 do not. Excluding scale 1 within the model cannot establish a decrease when input can shift either way. It also cannot establish a structural change or a retinal mechanism. The source label is known only in the simulation.

### Which conclusions depend on assumptions?

* With the same marginal reader probabilities, changing ρ from 0 to 1 changes the hidden share among agreeing readers from 30.8% to 40%. Masking alone does not make their errors independent.
* If coverage and unanimity can be dependent within each class, their intersection in that class is between max(0, coverage + unanimity − 1) and min(coverage, unanimity). With the base class sizes and margins the hidden fraction can range from zero to **38.1%** when the selected total can vary. Holding the selected total at 1,200 tightens it to **0–368 of 1,200**. [A stronger construction](selection/README.md) keeps the entire table of reader votes, field pass, true vertical loss and recording acceptance fixed. Even then, the hidden count ranges from 0 to 368 among the same 1,200 and from 0 to 126 among the same 402 accepted losses under whole-slot accounting. These extremes relax dependence assumptions and need not occur together.
* The true scale-loss fraction among the 1,200 is 804/1,200 = 67% in the base example. Technical selection changes it to 402/699 = 57.5%. Reversing acceptance to three quarters with loss and half without gives 603/801 = 75.3%. Qualification can move an estimate either way.
* [All 972 selection combinations](selection.csv) vary class mix, sharing, field sensitivity, false passes, qualification and the connection between structure and response. Fractions are exact. These are specified alternatives with no probability assigned to a scenario. They cannot estimate how often visibility explains a real grade change.

**Decision for review.** Check whether the structural grade was actually observed, whether the complete same region was visible on each acquisition, and whether independently recorded information can constrain the direction of effective input. If that last check fails, preserve both possible scale directions. A profile that fails ordering within a visit stops the analysis earlier. Keep exclusions and the complete roster. Records [filled from later grades](../leads/provenance/README.md) do not qualify as observations.

Run `python -B -S validation/profiles/simulate.py` and `python -B -S validation/profiles/replay_joint.py`. Python 3.11 or later suffices. The first checks the stored tables and mathematical constructions. The second checks the actual archive code. All assumptions beyond the [general plan](../leads/PLAN.md) are exploratory.
