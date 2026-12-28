# What can be reproduced

Use a full project copy. From the root run

```text
python -B -S validation/next/replay.py --node
python -B -S validation/next/parallel/batch.py
```

The first command checks **48 commands** with up to four concurrent jobs. Use `--jobs 1` to serialize or `--list` to inspect the command set. Without Node, omit `--node` for the 43 Python commands. Python 3.12 was used here. These checks use the standard libraries. They make no web requests, do not change the stored observations and skip the original media. The second command checks the [six recorded full-suite timings](parallel/Batch.md) separately.

## Cross-checks and failure cases

| Calculation | Check |
|---|---|
| [Shayan bounds](selection/README.md) | Two readings across 480 rows. Direct count logic, independent tests of the floors and 240 browser combinations. [A fixed example](selection/reference/Sharp.md) checks 945 candidate partitions per panel, opposite offsets in fellow eyes and the distinction between strict and inclusive thresholds. |
| [Measurement reference](shayan/README.md) | Both coordinate readings and both wave sign conventions. A feasible peak count is distinct from a trace with a known identity. [A separate paper](repositories/Trough.md) checks the definition of the trough. |
| [Linkage](linkage/README.md) | Keep the real pairs, then hide the identifiers. The complete follow-up profiles move as units. A second calculation checks the attainable totals. |
| [EAU](eyes/README.md) | Side and date keys, all four mice, ambiguous entries retained, alternative rounding limits, and influence of one scan. No imputation of 0/0. |
| [Spatial sample](planes/README.md) | Twenty-six eyes in two related sets, 64 summaries and 729 toy tests. The browser routine separately checks 104 eye and layout combinations. |
| [Rat repeats](repeat/README.md) | Interval calculations for new and existing flags checked by a different enumeration, including ties. The separate scatter check retains only 24 separable readings. |
| [Minipig](pig/README.md) | Seventy-two reports, 288 printed steps, side links and marker geometry. [Two independent methods](pig/smooth/Exact.md) and the [browser routine](tool/curves-test.cjs) agree across 660 input scenarios. Twelve have two separate compatible intervals. [Calendar grouping](pig/session/README.md) checks 120 summaries against individual fits. |
| [Review tool](pilot/README.md) | The fictional example and ten Python tests cover missing rows, fields, reads, order and prior status. Browser-script and Node routines matched the Python result on 104 tests with usable reports and rejected the same 80 invalid cases. |
| [Graph and timings](parallel/README.md) | Verify 33 arrows within the current 20 tasks plus W7, the generated figure, dependencies, optimal stage counts and the exact numerical digest across 37 solver passes. |

The [optional browser test](tool/browser.cjs) uses Playwright and Chromium. It checked 35 layouts, local input, invalid amplitudes, disconnected intervals, generated templates, both study windows, refusal to mix schedules, and removal of stale results. It observed no unexpected requests or values in local or session web storage. It is separate from the 48 checks. The website links are ordinary navigation and were not followed during the offline test.

## Scope of reproduction

A clean checkout tests the packaged readings and calculations. It cannot re-establish anonymous identities, certify the authors’ baselines or audit unpublished grades. Source-specific checks are described for [Shayan](shayan/Methods.md), [Gutowski](eyes/README.md), [Tang](tang/README.md), [the original recording archive](pig/Source.md), [the earlier Bristol optical counts](planes/README.md) and [article retrieval](Search.md). Some checks use the original public files, exact source versions or optional packages. These are deliberately outside the small replay. Earlier controls have [their own verification record](../profiles/mouse/Checks.md).
