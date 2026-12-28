# Mouse study verification

The [analysis plan](PLAN.md) was published in [9d053a99](https://github.com/beta-cygnus/uveitis-research/commit/9d053a991a9a0569011bf0be2e3754864c7940d8) before the new mouse count calculations. The data had already been inspected for other outcomes. An anonymous [public source copy](https://github.com/beta-cygnus/uveitis-research/tree/6b300f1fb5cded5ec3609db4a4691242fbd806b7) reproduced both the normalized records against the deposited archive and the planned aggregate results. The subsequent [interactive version](https://github.com/beta-cygnus/uveitis-research/tree/a6140bff4ac4b298eca247ae7e880d11b4f2f368) matched 694 tracked files. Its offline display, rebuilt counts and independent browser comparison passed on that clean copy.

## Verified public downloads

On 28 December 2026 at 10:33:39 UTC, [v2026.12.28-mouse](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-mouse) was published from [0fdce97b](https://github.com/beta-cygnus/uveitis-research/tree/0fdce97b2a1a448dd74abce8678d4c333a7b2d9d). The public owner, tag, latest-release listing and all seven downloads were checked without authentication. Both archives matched their SHA-256 manifests and the tagged Git tree. The compact kit has 19 files plus its manifest. The full project has 699 files plus its manifest.

The **downloaded** full project passed all 166 core commands with 257 unit tests and all 42 supplemental commands including 29 tests across the three direct Python suites. Both suites also passed on the clean public source. The three offline HTML tools in the kit were byte-identical to the corresponding tested files in the full download. The separate two-visit kit check passed the fictional example with and without ERGs, the independent SQL comparison and browser checks at four screen widths. No network request was observed in those browser tests.

The release checks covered 160 CSV files, all JSON and SVG files, all 131 task outputs and local targets for 1,669 Markdown, 45 HTML and 25 PDF references. This verifies the released files. It cannot establish external website availability or biological validity.

| Download | Bytes | SHA-256 |
|---|---:|---|
| [Bristol-Mouse-Graph.png](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Bristol-Mouse-Graph.png) | 258,826 | `a5247d51769f1556fb69881629ac0a0ce74f9b98918dbd761d1af526359648e1` |
| [Bristol-Same-Eye-Kit.zip](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Bristol-Same-Eye-Kit.zip) | 158,320 | `dc30ec445b2d320f3b5e208cd1cc0a0bd576868907e48baecab62f4b7caa9a81` |
| [Bristol-Same-Eye.zip](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Bristol-Same-Eye.zip) | 2,274,738 | `c62a0366b09175f34b04fc83e4bc390481cd6049b062033f88fab635e8ad8d55` |
| [Mouse.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Mouse.html) | 40,400 | `067874a6cfb44965ef144aa1cdefc9ecc00154646e9c70db59f59c40b064a3d2` |
| [Profile.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Profile.html) | 60,129 | `b9c755500fa8e747187a818af3b46f55ece32298de042307a8406d709c5f7223` |
| [Profiles.pdf](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Profiles.pdf) | 49,448 | `dfd7541f541c2f531d7e4cc8cd74cb71132ac8ff71138d6ea5c6c885bccfe2c2` |
| [Validation.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Validation.html) | 82,910 | `9b2f20cb7edd21ea203f1153b0bc03f6a98001f179d7e1b5b26d4ba1805984a2` |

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
