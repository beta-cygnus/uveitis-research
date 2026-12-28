# What if the number of vitreous declines is itself unknown?

**A missing vitreous grade can change both the event count and its denominator.** The [archive audit](../archive/README.md) counts fully graded pairs. The [lost-view check](../missing/README.md) keeps every measured vitreous decline. This optional sensitivity asks what fraction of **all** vitreous declines on the original schedule could coincide with a structural rise if every blank grade had a meaningful value on the same scale.

Use the sensitivity only for a comparable, verified retinal field, eye, grading scheme and visit schedule. Every observed grade stays fixed, including partial views with recorded grades. A hypothetical blank vitreous (V) or structural (S) grade may take any integer 0–4. Each eye has a single state at each visit, shared with both neighbors. The calculation neither recovers that state nor assigns probabilities.

**Stop at the observed counts** when the assumption fails. A lost field, extreme detachment or other nonvisibility may leave no meaningful ordinal grade. Source code 5 for nonvisibility remains a lost view under the [archive input rules](../archive/README.md). Never recode it as a measured 0 or 4. A visible recorded 4 is different. The program cannot verify comparability, detect omitted animals or determine whether a missing grade makes sense.

## Two fictional eyes

Use this folder, the sibling archive module and Python 3.10+.

```sh
python -B denominator.py synthetic.csv --schedule 0,7,14
python -B test_denominator.py
```

| Eye | V | S | Drops | Drops with rises |
|---|---|---|---:|---:|
| A | 2 → ? → 0 | 0 → 1 → 2 | 1 or 2 | Every drop |
| B | 2 → 1 → 1 | 0 → 0 → 0 | 1 | 0 |

At the example one-point thresholds, fully observed intervals give 0/1. In every hypothetical completion A has at least one decline. The only possible pooled fractions are **1/2 and 2/3**. Dividing separate count extremes would suggest 1/3 to 1, but neither endpoint can occur.

Two other pitfalls follow from the same rule.

* With V = 2 → 1 → 0 and S = 0 → ? → 1, exactly one of two drops has an S rise. Assigning a different middle S to each interval would falsely permit zero or two.
* With both grades absent in the middle, comparing (2,0) directly to (0,2) would count a joint change. A possible middle (2,2) instead separates the S rise from the V drop. At a two-point drop threshold, a middle V of 1 gives no qualifying drop at all. Never skip the middle slot.

## Interpreting the JSON

Use the original nine-column CSV and explicit schedule. ERG fields must pass the archive parser and have no role in the result. Optional `--v-drop` and `--s-rise` are integers 1–4. Both commands accept `--archive DIR` pointing to trusted companion code. The program emits aggregate JSON without identifiers. It makes no uploads or output files. Keep even small counts private.

* `recorded` counts blank V and S visits, adjacent intervals with both V grades, measured drops, and the subset with all four grades available. The complete fraction divides `both` by `complete_drops`.
* `hypothetical` gives marginal count limits, whether a zero denominator is possible and two attainable ratios. Each endpoint includes its own numerator and denominator. Both endpoints are null if **every** completion has zero drops. Otherwise the bounds concern positive denominators only. Intermediate fractions may be impossible.
* Intervals have equal weight. Animals with two eyes or more drops contribute more. This is a pooled interval fraction, without independence assumptions or a sampling confidence interval. No inference about true injury or retinal function follows.

## Why the limits are exact

Let N count drops with rises and D count drops. For a trial fraction p/q optimize qN − pD. This is additive over adjacent intervals. For each possible current (V,S), retain the best score and, on a tie, the largest D. Future scores depend only on the current state, so discarded histories cannot improve a solution. Sum optimal counts across eyes before taking a ratio. Identical grade patterns can be counted by multiplicity. No independence of biological measurements is required, only unrestricted choices of the hypothetical blank values.

For the maximum start at 0/1, for the minimum at 1/1. A nonzero optimal signed difference yields a strictly better fraction N/D for the next step. A zero optimum certifies the bound. Since zero drops imply zero numerator, the largest-D tie rule selects a positive-denominator witness whenever one is possible at that optimum. Strict improvement over finitely many attainable fractions guarantees termination. Arithmetic is integer throughout optimization.

Each pass examines at most 25 × 25 transitions per interval, retaining only current state scores and a bounded transition cache beyond the input patterns. [Tests](test_denominator.py) compare direct enumeration across all 1,296 two-visit patterns, every threshold pair on a longer sequence, multiple eyes, shared visits and zero denominators.
