# Reproduce this Bristol review

**28 December 2026 UTC.** The local release candidate passed all 166 commands and 256 unit tests. The [discussion note](../Review.pdf) and [offline tool](../Validation.html) use the [evidence review](README.md) and [fictional demonstration](../window/README.md). Independent replication of the three preclinical evidence requirements remains open. Software checks do not confer scientific validity.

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
