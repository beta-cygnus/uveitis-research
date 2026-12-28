# Offline workbench

Download [Explore.html](../Explore.html) and open the saved file in a modern browser. No server, sign-in, install or internet connection is needed. The GitHub file viewer shows source code. Use its download control. The page works when copied out of the repository.

1. **Visibility** compares an optimized ceiling with model expectations. The maximum uses a budget of *at most* the specified number of changes across unrestricted compatible histories. The probability rows place *exactly* that many changes within selected histories. Missingness mechanisms are unmeasured.
2. **Eye match** splits the [Auckland totals](../source/README.md) as evenly as possible. Exchange one mouse’s two structural histories across all dates. The [comparison](../pairing/README.md) can reverse despite identical input totals. The grades and correspondences are illustrative.
3. **Thickness & ERG** recomputes a conservative intersection for ten assumed common eyes in one independent mouse series. Vary the band, electrical criterion and reading error. Requiring the written fundus mean is deliberately more conservative than using ten positive plotted markers.
4. **Optics** inverts a hypothetical rising response. A weak input is the limit of low reference saturation. Compare the same eye’s first two readings with a fictional 20% difference. The simple model can fail when more light no longer raises the measured response.
5. **Local function** allows both light gain and a regional response loss. The [regional model](../spatial/README.md) separates the largest hidden loss from a loss that forces a global change. The shaded band covers a set of hypothetical readings.
6. **Check records** runs the [archive counts](../archive/README.md), [whole-history uncertainty](../intervals/README.md), [lost views](../missing/README.md) and [next scheduled visit check](../persistence/README.md) together. Compare one prespecified window with both views clear, then examine partial-to-clear pairs. Counts elsewhere pool windows and must be interpreted separately. Examples are invented. Verify fields, schedule, identifiers, missingness and grading conventions against the original study before using any output.
7. **Evidence** explains the decision, its relationship to prior work and its limits.

Use approved pseudonymous animal records only. Do not put private files or outputs in a public checkout. The page reads a file only when requested and has no network calls, analytics, local storage or upload control. It displays aggregate results. **Clear** discards the selected file and displayed results. Browser history, local downloads, screenshots and external links follow your system's own policies. Source links open the internet only when clicked.

## Rebuild or check

From the repository root, the standard library with Python 3.11+ suffices to build and verify the page. The optional display, parity and browser checks use Node.js 18+. The last check also requires Playwright with a local Chromium browser. Set `CHROME_PATH` to the browser executable when using an existing installation.

```sh
python -B app/build.py
node app/display.cjs
python -B webcheck/parity.py --page Explore.html
python -B webcheck/extended.py
node app/test-page.cjs
```

Only `python -B app/build.py --write` regenerates the page. Inputs are the template, CSS and script here, [browser library](../webcheck/README.md), four fictional CSVs, [bilateral histories](../source/README.md), [placement](../model/placement.csv), [costs](../model/costs.csv) and [mouse counts](../thickness/snapshots.csv). The optical equations are computed directly. Generated script hashes restrict execution and external connections are disabled by the page policy.

The display test runs the trusted project page code with a small in-memory substitute for document elements. It checks 84 possible matches and windows, 208 placement rows, 1,080 thickness settings and 720 optical combinations including 108 tabulated references, plus 555 regional settings. The separate browser test exercises seven views at widths of 320, 390, 768, 1024 and 1440 pixels. It checks actual controls, example rows, invalid CSVs, stale results and request attempts while offline. None of these tests verifies a biological hypothesis.
