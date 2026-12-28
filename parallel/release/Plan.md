# Can the earlier forecast predict the shipped verifier?

## Freeze before timing

Use the unmodified [public full ZIP](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-validation/Bristol-Validation.zip) at [1364c6d](https://github.com/beta-cygnus/uveitis-research/tree/1364c6df62e898ec8daefa94b156d01b7fb1a577). SHA-256 of the ZIP is `5bf099c4ea1e16d977cff1b67c6e3fd746c6462f818cf9984ab6f6ab3b55eb38`. Check every archived file and the manifest before timing. Use Python 3.12.14, Node 24.15.0, Playwright 1.62.1 and Chromium 159.0.8154.113 on this shared Windows host. Prior acceptance checks verified the outputs. Their wall times do not enter the forecasts or the new sample.

Time the entire command `python -B -S verify.py --browser --jobs n` through process exit, including coordinator startup, checking the output of each child, browser launches and worker shutdown. The outer log check is excluded. Pass conditions are exit code zero, no error stream, the expected 166 successful command names in order and 256 unit tests on each run. Require identical output bytes after normalizing line endings. No changed files, edited commands, concurrent copies of the benchmark or downloads for the tested workflow.

The released default is four workers. As shipped, only four-worker browser runs use the new interleaved, browser-serializing order B. The three smaller worker counts use order A. The work and outputs are fixed. This measures the deployed choice of concurrency **including scheduling**, so do not attribute all observed acceleration to worker count alone. The [earlier constant-order experiment](../kernels/README.md) answers the narrower question.

## Balanced design

One warm-up at four workers, then the four blocks 1243, 2314, 3421 and 4132 in that order. Each count appears once per position and each within-block predecessor is balanced. Keep all 16 trials, including slow runs. Retain a failure log and restart the whole experiment after correction if a check fails. No tuning during measurement. Publish run order and times, runtime and source digests, median, range, per-block ratios, overall speedup T1/Tn, efficiency T1/(nTn) and time saved against the next smaller worker count. These are local results, with no direct timing claim for human analysis or agent discoveries.

## Two forecasts locked before measurement

The previous [152-command worker sweep](../kernels/metrics.json) gives medians in seconds of 58.51879760, 35.15684175, 23.60572825 and 18.78602940. Both forecasts use only those times and the prior [paired order trial](../kernels/order.json). Scale the new forecasts by **only the new serial median**. Use (forecast − observed)/observed and a ±10% tolerance separately at 2, 3 and 4 workers. Score the two models separately with no selective substitution.

| Forecast Tn/T1 | One | Two | Three | Four |
|---|---:|---:|---:|---:|
| Amdahl, fixed f | 1 | 0.600778607761 | 0.467704810349 | 0.401167911642 |
| Earlier measured ratios, adjusted for schedule | 1 | 0.600778607761 | 0.403387103258 | 0.304234634169 |

* Amdahl supplies Tn/T1 = f + (1 − f)/n with the **previous** f = 2T2/T1 − 1 = 0.201557215523. Its four-worker prediction is 2.493× speedup.
* The alternative reuses each previous observed ratio. Only at four, multiply by 0.947696003277, the previous median paired B/A time ratio. This predicts 3.287× speedup, without assuming why the first fit missed. Neither method corrects for startup overhead or the 14 added commands.
* Also estimate f from the **new** one- and two-worker medians and check its predictions for three and four separately. Report signed errors even if any effective fraction lies outside [0,1]. At each n above one, report the equivalent fraction (nTn/T1 − 1)/(n − 1) as a diagnostic. It is not a measured code fraction.

The fastest median identifies the locally preferred setting for this release. A universal claim about maximum speed requires stronger assumptions. The task schedule proof states its assumptions separately.
