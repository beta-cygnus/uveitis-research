# Reproduce this Bristol review

**28 December 2026 UTC.** Use [the two-visit form](../Review-plan.md) with the compact kit. The [full-schedule form](../Longitudinal-plan.md) belongs with Explore.html. The [current register](../TASKS.md) and [latest check instructions](../parallel/Status.md) cover the correction and [166-command trial](../parallel/release/Results.md). Run `python -B -S parallel/review_checks.py` separately to verify the current graph and eight additional commands. With `--kit PATH` it checks the separately extracted reviewer kit too. These supplemental commands are outside the timed queue.

## Verified public downloads

[v2026.12.28-validation.1](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-validation.1) was published on 28 December 2026 at 08:54:28 UTC from [b3a2f263](https://github.com/beta-cygnus/uveitis-research/tree/b3a2f2635150862d5b6a47cc01dbaeeed15ee8a1). The release tag, owner, latest-release listing and all five anonymous downloads were verified. Each download matched the local file and the SHA-256 digest in the release notes. The compact kit’s 14 files and the full archive’s 580 files matched their manifests and the published source tree. Both archives include one additional checksum file.

| File | Bytes | SHA-256 |
|---|---:|---|
| [Bristol-Review-Kit.zip](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation.1/Bristol-Review-Kit.zip) | 78,488 | `a5c17bca35b1214b49fd25c35ff063420975120e35f804df40e9e9a452d68868` |
| [Bristol-Task-Graph.png](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation.1/Bristol-Task-Graph.png) | 115,273 | `1afbe9eeee5c8b136cbfe56d482c0dc5ac09e3bb2ed19a69c35d6c430aced540` |
| [Bristol-Validation.zip](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation.1/Bristol-Validation.zip) | 1,874,990 | `83cddc4111789ba401de72147eee970a79146e4e2fbd3fb792655be62ff2d841` |
| [Review.pdf](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation.1/Review.pdf) | 49,554 | `97d9bcdbdebf4936d714ac380e6e99dfbfb9c8662351c892cf7b79d078180ddd` |
| [Validation.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation.1/Validation.html) | 82,768 | `9e84c1c7e8b5cff38b4abe18570ad90b7b80587d94a9e65d406cbf06c83d8cd8` |

The **downloaded** full project passed 166 of 166 commands with 256 unit tests and zero failures. The saved graph and eight supplemental checks passed. Checking the separate compact kit as a ninth supplemental command also passed. The browser loaded the downloaded kit at four widths, read the fictional files from disk, omitted and restored the ERG file, and cleared the form without a network request. No private source rows were used.

The source export for that release matched all tracked files. Checks covered 143 CSV files, the JSON and SVG files, 108 task artifact paths and 1,217 Markdown, 43 HTML and 20 PDF references to project content. External website availability and biological validity require separate evidence.

## Corrected package

In a [clean public preflight copy](https://github.com/beta-cygnus/uveitis-research/tree/1f934c76a3a0aad16ef3786aabfc5d0e40e071a9), all 580 files matched the tracked source. Both ZIPs passed independent manifest and content comparison. An extracted copy passed 166 commands with 256 unit tests. The graph and all eight supplemental commands passed, as did a further test of the separately extracted compact kit. With the network disabled, the kit showed the expected fictional outcomes at four widths. The files could be selected from disk, checked with or without ERGs, and cleared. No network requests were observed.

The day-60 [ERG denominator check](reference/README.md) is an analysis of reported percentages. The [two-visit form](../Review-plan.md) now matches the compact report. The [lab instructions](../Review.md) distinguish per-visit trace counts across all endpoints from accepted pairs at the chosen endpoint. The HTML and its calculations are unchanged from the original validation release. No new independent eye key was identified.

[Corrected release](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-validation.1) · [Compact kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation.1/Bristol-Review-Kit.zip) · [Full archive](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation.1/Bristol-Validation.zip)

## Original validation release

The [public preflight snapshot](https://github.com/beta-cygnus/uveitis-research/tree/f3628fae4c01f2126e25a6c2f36d576bf17fea32) matched all 557 tracked files. Clean copies passed each of the three modes below, including all 166 commands and 256 unit tests for the full browser replay. The [discussion note](../Review.pdf) and [offline tool](../Validation.html) use the [evidence review](README.md) and [fictional demonstration](../window/README.md). Independent replication of the three preclinical evidence requirements remains open. Software checks do not confer scientific validity.

We checked 143 CSVs for row widths, parsed the JSON and SVG files and checked the destinations of 1,070 Markdown, 43 HTML and 20 PDF links to local project files in the preflight snapshot. No unresolved local targets were found. This does not certify availability of external websites. A separate check opened the compact ZIP contents offline, loaded the supplied files from disk, omitted and restored ERG data and cleared the report at four screen widths. No network requests were observed.

## Pick the least expensive check

| Scope | Command from the project root | Expected commands |
|---|---|---:|
| Calculations, public derivatives, tests and saved benchmarks | `python -B -S verify.py --python-only` | 154 |
| Also compare the JavaScript engines and browser calculations | `python -B -S verify.py` | 162 |
| Also exercise the local HTML pages in an installed browser | `python -B -S verify.py --browser` | 166 |

Use Python 3.11 or later. The first option needs only its standard library. For JavaScript checks use Node 18 or later. For the full check install Playwright for Node and an available Chromium build. If necessary point `CHROME_PATH` to that browser and make Playwright available through `NODE_PATH`. Downloads and remote services are unnecessary during replay. A project checkout or complete extracted archive is required. Use trusted code and preserve LF line endings. A ZIP download is simplest. Never add private records.

The [verifier](../verify.py) defaults to four concurrent jobs. For a smaller machine use `--jobs 1`, `2` or `3`. Worker counts other than four, and runs without the browser option, use the original submission order. Use `--list` to identify what a mode checks. This does not launch the tests.

## What the checks cover

* [Two independent engines](../window/Parity.md) agree on 44 valid aggregate reports and 48 rejected cases. The optional `node window/parity.cjs --large` raises these counts to 45 and 49 by exercising 25,000 and 25,001 eyes. [SQL](../window/Independent.md) independently checks the fictional example at five sets of thresholds. [Visibility](../window/test_visibility.py) and [recordability](../window/test_status.py) have separate focused checks.
* The [browser test](../decision/test-report.cjs) exercises file selection, interrupted reads, clearing, missing observations, incompatible values and four viewport widths. [Other checks](../decision/README.md) cover 208 budgets, 5,013 conditional states, 21,060 grade inputs and 6,675 amplitude comparisons. The project does not transmit source rows. Use a trusted local browser and keep any small counts private.
* [Bristol arithmetic](ward/README.md) checks the constructed counterexamples. [The direct replay](ward/alt/demo.py) feeds five invented rosters to the actual report. [The register check](register.py) confirms 62 selected records and links to local evidence notes. The papers are not re-downloaded by the verifier.
* The [four-agent proof](../parallel/Graph.md) checks every prerequisite. The [fixed-work experiment](../parallel/kernels/README.md) and the [order trial](../parallel/kernels/Dispatch.md) replay saved logs without retiming. Those trials use 152 frozen commands and 234 unit tests. Their times do not describe the expanded release.
* The [earlier release](../VERIFICATION.md) has separate file counts and a different full-schedule CSV. The current two-visit check uses a separate [roster and tables](../Columns.md).

The compact kit contains the note, a walkthrough, a blank planning form, column instructions, the standalone tool and invented and blank tables. Read `Review.md` first. The full ZIP includes every tracked project file. Both carry a `SHA256SUMS.txt` file for their contents.
