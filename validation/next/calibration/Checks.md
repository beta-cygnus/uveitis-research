# What was independently checked?

On 28 December 2026 UTC the [public calculator and research snapshot](https://github.com/beta-cygnus/uveitis-research/tree/9f2c11e4c0719cb44278de2d54c26f10b7df1d7e) matched the local Git archive on all **943 tracked files**. The independent download passed the tests below. This records the tested snapshot before adding this receipt, final task states and release metadata. Each package has its own verification record.

## Reproduce the recording checks

From the full source tree with Python 3.12 and assertions enabled, run

```text
python -B -S validation/next/calibration/replay.py --node
```

This passed **28 of 28 commands** with four concurrent jobs. Omit `--node` to run 24 standard-library checks, or use `--list` for the commands. The earlier archive passed 48/48 commands. The two base suites separately passed 166/166 with 257 tests and 42/42 with 29 tests. Some checks overlap. These counts measure software checks only.

| Claim | Challenge | Result |
|---|---|---|
| Three-visit chart compatibility | [Alternative polygon and matching calculation](check_grid.py), [full positive constructions](verify.py) | All 448 rows of 12 settings matched. All 78 lower-boundary assignments satisfied the verified intervals. |
| One changed eye or reference can overturn a result | [Explicit permutations and exact limits](Loss.md) | Confirmed for both readings. Near one limit the needed [baseline ratio](Ratios.md) can diverge. |
| The minimum shared shift can depend on other errors | [Independent interval and step analyses](observed/Interpretation.md) | All 77 comparisons and 44 threshold brackets checked. The [step omissions](observed/Steps.md) confirmed the dependence on the selected strengths. |
| Local arithmetic and stopping behavior | [Pair](fit-test.cjs), [intake](intake-test.cjs), [joint](joint-test.cjs) and [aggregate](combined-test.cjs) checks | Python and JavaScript agreed on 825 recorded subsets and 171 generated pair cases, 37 fictional reports and 61 rejections, 405 joint profiles, 91 combined reports and four excess-visit rejections. Many reuse the same 11 profiles. |
| Input direction | [Two interval constructions](bridge/Inputs.md), [unchanged-input grid](bridge/Unchanged.md) and [exact boundary](bridge/NoShift.md) | Both slope choices were checked. All 132 zero-offset comparisons also agreed with the earlier method. |

## Independent optional optimization

With highspy 1.12.0 and NumPy 2.3.5, run the three scripts below **without** `-S`. They use only public tables or explicitly constructed cases. Their answers are checked with rational arithmetic. These dependencies are unnecessary for the browser and standard replay.

* [records/lp_audit.py](records/LP.md) agreed on 834 decisions, including 12 synthetic cases that would require zero inverse gain.
* [bridge/optional.py](bridge/Optional.md) independently reproduced all 1,056 unchanged-input entries. Removing curve restrictions changed none of the 176 continuous minimum-offset answers at those particular gain caps and reading allowances.
* [bridge/endpoints.py](bridge/endpoints.py) checked 80 peak and input combinations. These discrete points supplement the continuous proofs.

## Offline interfaces and archive integrity

[The recording browser check](browser.cjs) passed 48 view and width combinations from 320 to 1,180 pixels, both slope choices, all four per-value settings in the unchanged-input table, 5,376 matrix flags across 224 collapsed chart rows, step omission, fictional downloads, local imports, invalid files and cancellation of a 2,048-row input. It observed no external request or use of local or session storage. The [earlier explorer](../tool/browser.cjs) passed 35 layouts and its file checks. These are functional checks in Chromium. They do not certify all browser or host privacy behavior.

With Playwright and Chromium already installed, run `node validation/next/calibration/browser.cjs`. Set CHROME_PATH to a compatible browser binary if needed. The checked snapshot contained 209 rectangular CSV files, 35,178 data rows and 30 PDF links. Relative project links and public repository file links resolved in the source tree. The new single-page brief and task figure were visually inspected.

**Limits.** No computational check confirms the original eye key, field grades, experimental error bounds or clinical validity. The three [independent evidence requirements](../../PLAN.md) remain open.
