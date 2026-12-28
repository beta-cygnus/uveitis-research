# Does screening save work?

**For a guaranteed saving over full review, the fixed screen is at least as good as this two-stage plan.** All 19 deferred visits can be needed. Two stages save effort only if the visits skipped are worth more than the extra overhead. No timing or probability data were observed.

## First specify the task

The [fixed list](../Possible.md) and [adaptive order](../adaptive/README.md) require both visits for every same-eye fall in vitreous grade V with a rise in structural grade S. They assume exact bilateral V and S sums, stable eye identity, the study-specific caps and six terminal eyes at S = 3. The [uncertainty analysis](../quality/README.md) shows why even small errors can remove most of the saving. Stop exclusions if these assumptions fail. If complete grades are already cheap to access, use them all.

* **Original record review** costs shared visit effort plus both eye costs. This is the default.
* **Arithmetic reconstruction** can use the cheaper eye if its V and S are both known and the exact sums cover those two eyes. Subtraction recovers the other grades but cannot verify that eye's source, field or visibility. `--infer` applies this same cost convention to all three strategies. It keeps the published visit order.
* **Only a yes/no label per window** is a weaker task. An inferred positive can suffice. The fixed list still needs 58 visits, but a favorable adaptive certificate needs just 36 (6, 7, 7, 5, 7, 4 by mouse). This result is separate from the cost calculator. A single guaranteed positive, M4 weeks 7–8, identifies neither the affected side nor biological progression.

## Break-even rule

Use nonnegative **incremental** costs, counting each visit once. Let O be the cost of the 14 visits omitted up front, H the extra cost of screening all sums, P the additional adaptive planning cost, B the second-order setup, and q the extra charge per later visit. Let D be the regular cost of deferred visits ultimately skipped and n the number requested later.

* Fixed saving against all 72 = O − H.
* Adaptive saving against fixed = D − P − n q − B if n > 0. Omit B if n = 0.
* Add the two savings to compare adaptive against all. Require strictly positive saving. For a conservative guarantee with uncertain prices, use lower bounds on omitted costs and upper bounds on extra charges. Recalculate if billing depends on bundles.

The [calculator](value.py) reports sharp limits for each n. Only 393,216 of 524,288 deferred subsets are possible. M6 week 12 implies week 10. Week 11 has V sum 1 and S sum 3. To allow an event into week 12, one eye must have V = 1 and S ≤ 1 at week 11. Its fellow has V = 0 and S ≥ 2, compatible with an event from week 10 where that fellow could have V = 1 and S = 0. Both neighbors must be checked. The other 17 requests can vary freely. For each permissible choice of the linked pair, price the cheapest and costliest remaining requests.

## Run offline

```text
python -B bridge/value/value.py --screen 2 --plan 1 --batch 3
python -B bridge/value/verify.py
```

With [unit visit costs](uniform.csv), this synthetic example makes fixed review cost 60 against 72. Adaptive costs 42–64, tying fixed at 15 later requests. Positive savings favor the screen. Negative values indicate extra effort.

Pass a local copy of the CSV as a positional argument for unequal costs. Split groups into rows as needed, keeping totals of 14 omitted, 39 first, 17 other deferred, one M6w10 and one M6w12. Enter nonnegative costs in one unit with up to six decimals. Use `--premium` for q. No identifiers or grade records are needed.

The [independent check](verify.py) enumerates legal splits of the [published projection](../../components/projection.csv). For each mouse it tests possible follow-up sets and the smallest favorable read sets. Each known visit must have one allocation resolving all neighboring unread comparisons together. For labels alone, a comparison is resolved if all completions agree. For source review, every positive must be opened at both ends. Each of the 58 fixed visits can change a label while holding all others constant. These checks concern the specified schedule and archive only.
