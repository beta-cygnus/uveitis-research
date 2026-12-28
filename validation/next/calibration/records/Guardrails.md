# Three checks before interpreting a fit

These **invented examples** exercise [the local calculator](README.md). Each pair below is (a magnitude, b magnitude) in µV. Keep the offset limit at zero. Run `python -B -S guardrails.py` here.

## Two separate passes can contradict each other

| Visit | Strength 1 | Strength 2 |
|---|---|---|
| Baseline | (100, 102) | (200, 204) |
| Later 1 | (100, 140) | (200, 280) |
| Later 2 | (140, 100) | (280, 200) |

At 10% allowance the calculator reports **two gain-only fits**, each against a separately fitted baseline. In each comparison the possible b/a ratios overlap the baseline range. Doubling both measurements preserves the gain across strengths.

**No single fitted baseline can explain both visits, even with unrestricted shared shifts.** At the first strength later 1 must have b>a, since 140/1.1 exceeds 100/0.9. Later 2 must have b<a by the same reasoning. A shift shared by a and b cancels in b−a. Multiplication by a positive gain preserves its sign. One baseline difference cannot have both signs.

## Zero tolerance includes printed rounding

Start with (1, 2) and (2, 4). Multiply all magnitudes by 4/3, then report (1.33, 2.67) and (2.67, 5.33). At 0% even unlimited shifts fail because b−a implies gains 1.34 and 1.33. At 0.25% the original gain fits without shifts. The example allowance bounds each value separately. It is neither a general rounding rule nor a measured error limit.

## A complete table can have the wrong labels

Use (1, 2) and (2, 4) unchanged at both visits. Swapping just the later strength labels changes a gain-only fit to incompatibility. The implied gains become 2 and ½. A missing row or lack of quality acceptance stops the calculation. Removing a whole strength everywhere still leaves a complete smaller table. Check the original roster, strength labels, visits, references and trace quality before interpreting counts.
