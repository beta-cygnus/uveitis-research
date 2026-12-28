# Mouse study verification

The [analysis plan](PLAN.md) was published in [9d053a99](https://github.com/beta-cygnus/uveitis-research/commit/9d053a991a9a0569011bf0be2e3754864c7940d8) before the new mouse count calculations. The data had already been inspected for other outcomes. An anonymous [public source copy](https://github.com/beta-cygnus/uveitis-research/tree/6b300f1fb5cded5ec3609db4a4691242fbd806b7) reproduced both the normalized records against the deposited archive and the planned aggregate results. The subsequent [interactive version](https://github.com/beta-cygnus/uveitis-research/tree/a6140bff4ac4b298eca247ae7e880d11b4f2f368) matched 694 tracked files. Its offline display, rebuilt counts and independent browser comparison passed on that clean copy.

## Reproduce locally

From the full project root with Python 3.11 or newer, use `python -B -S validation/leads/replay.py --python-only` for 38 top-level commands. Drop `--python-only` with Node 18 or newer for 40 commands. Use `--browser` with Playwright and an installed Chromium browser for 42. See [core verification and browser settings](../../leads/Verification.md). The earlier 166-command driver remains separate.

| Check | Scope |
|---|---|
| [Source](source.py) | 132 normalized shapes in 66 mice. The 12 eyes of six older controls remain separate from the primary four panels. Add `--archive PATH` for the original [G-Node zip](https://doi.gin.g-node.org/10.12751/g-node.91g71z/). |
| [Direct order](cross.py) and [general solver](transfer.py) | Recalculate both orders, ties, eligibility and fixed-scale decisions. Reconcile 96 order and 48 detection summary rows including all paired categories. |
| [Matched cutoff](threshold.py) and [roster](stability.py) | Check the eye sets, tolerance effects, panel omissions and animal exclusions. |
| [Exact limits](frontier.py) | Compare the general solver at the boundaries and inside each region, including both directions and equal input. The 2,376 retained-fraction points yield 9,504 solver comparisons, plus initial eligibility. |
| [Display data](curve.py) and [page](build.py) | Recalculate all 800 split, error and reduction combinations. Check the single-file page and its script hash. |
| [Independent browser check](browser_check.cjs) | Read the normalized fractions again using integer products in JavaScript. Check 12 values for every combination of 100 reductions, two direction choices and four errors. The 9,600 comparisons cover both splits. Check presets and widths 320, 390, 760 and 1200 pixels with networking off. |
| [Timing](timing.py) and [graph](../../../parallel/mouse_graph.py) | Check hashes, a regenerated output, the recorded trial and four schedules against 23 tasks and 37 prerequisites. |

The number of curve rows and of browser states happen to coincide. The latter always displays both splits. Neither count is a sample size. Source code and examples cannot certify the quality of a recorded trace or convert a control into an independent disease series.

[What the result changes](README.md) · [Which questions remain open](../../leads/README.md) · [Schedule and timings](Timing.md)
