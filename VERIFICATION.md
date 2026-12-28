# Historical verification · v2026.12.28

These instructions and file counts refer to the original full-schedule release. [Current verification](validation/Verification.md) · [Two-visit report](window/README.md)

**28 December 2026 UTC.** The [public build containing the seven workbench views](https://github.com/beta-cygnus/uveitis-research/commit/270962536fed3dafcff760cd753bee33502f5bfd) matched all 251 tracked files when downloaded without a login. The full extracted copy passed **74 of 74 commands, including 148 unit tests**. The compact copy passed a separate offline browser check. The final package also checks the [12 Harvard file records](ledger/Harvard.md) and includes the updated research plan and task register.

The [earlier release](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28) at [c0af2aa](https://github.com/beta-cygnus/uveitis-research/commit/c0af2aa23c713d2a28ee025734f82838fe7ac74f) matched 255 tracked files. Its clean extraction also passed 74 of 74 commands with 148 unit tests. Release checks found 424 Markdown references, 27 workbench links and 14 PDF links pointing to files within the project, with no unresolved file targets. All 78 CSVs had consistent field counts. The tag and all four attached downloads were checked without a login. Each matched the local bytes and SHA-256 digest. Documentation on the main branch can advance after this snapshot.

## Choose the smallest useful check

Open the saved [workbench](Explore.html) directly in a modern browser to try the examples. See [Start](Start.md) and the [full-schedule review plan](Longitudinal-plan.md). No server or installation is needed to use the page. Keep all local animal data outside the public repository and do not enter human records.

For the checks below, extract the full archive and open a shell in the folder containing [verify.py](verify.py). Use a trusted copy with assertions enabled. All three runs check the same 148 unit tests. The larger runs add integration checks.

| Command | Requirements | Commands |
|---|---|---:|
| `python -B verify.py --python-only` | Python 3.11+ and its standard library | 69 |
| `python -B verify.py --jobs 4` | Also Node.js 18+ on PATH | 73 |
| `python -B verify.py --jobs 4 --browser` | Also Playwright for Node and an installed Chromium browser | 74 |

Use `--list` with any selection to inspect the commands. Use `--jobs 1` for sequential checks. The default is two workers. If using an existing browser, point `CHROME_PATH` at its executable. These checks ran with Python 3.12.14, Node 24.15.0 and Playwright 1.62.1. No study files, network access, paid service, GPU or private record is needed for these calculations.

## What passed

* **Source and grades.** The [plot replay](source/PROVENANCE.md) reproduces the candidates from recorded annotations. [Two implementations](proof/README.md) agree on 384 visibility settings. [The eye comparison](pairing/README.md) checks 144 combinations of plot reading, restrictions and time window, including unattainable comparisons when a group is empty. It replays 84 constructed matches and time windows against the archive checker. The [joint grade analysis](joint/README.md) examines 96 readings of the two structural measures.
* **Function.** The [thickness check](thickness/README.md) tests the dependence of a minimum overlap on plot resolution. [Regional response calculations](spatial/README.md) and [counterexamples](evidence/Identification.md) test what optical changes or a global electrical reading can conceal. These calculations do not supply a calibration.
* **Offline comparison.** The [Python and JavaScript cross-checks](webcheck/README.md) cover 576 successful report comparisons and 628 expected rejections, with fixtures reused across four functions. The [boundary test](webcheck/boundary.cjs) exercises 50,000 synthetic rows and rejection of 50,001, including the case where one animal contributes to both groups.
* **Display and privacy checks.** The [display test](app/display.cjs) verifies 84 eye matches, 208 miss-placement rows, 1,080 thickness settings, 720 optical cases and 555 regional settings. A [real browser test](app/test-page.cjs) exercises seven views at widths from 320 to 1,440 pixels, including keyboard input, invalid files, clearing stale results and offline request monitoring. The test observed no external requests. Source links intentionally open online when selected.
* **Parallelism.** The [benchmark](replay/README.md) fixes the same eight commands and 80,000 simulations. Median times were 4.4072, 3.1213 and 1.6720 seconds at one, two and four workers. Speedup at four was 2.636×. The Amdahl forecast from one and two workers missed the held-out four-worker time by 48.22%, outside the specified 10% tolerance. The replay verifies the timing log without repeating timings. This experiment measures a simulation batch only.

## Release integrity

The compact ZIP contains five working files and a list of checksums. The full ZIP contains the repository snapshot and a list of checksums. Both exclude original study media, local work notes, credentials, private archives and Git history. Check each ZIP against its release digest before extracting. In the folder containing `SHA256SUMS.txt`, systems with GNU coreutils can use `sha256sum -c SHA256SUMS.txt`. PowerShell users can use

```powershell
Get-Content -LiteralPath SHA256SUMS.txt | ForEach-Object {
    $expected, $name = $_ -split '  ', 2
    if ((Get-FileHash -LiteralPath $name -Algorithm SHA256).Hash -ne $expected) {
        throw "Checksum mismatch in $name"
    }
}
```

The automatic GitHub source downloads omit the extra checksum list. Compare the version to the release tag when reporting an issue. Include the failing command, software versions and a synthetic example only.

## What remains unknown

Tests reproduce computations on published derivatives and simulated examples. They cannot verify hidden eye assignments, regrade images, identify the onset of damage or establish the magnitude of a visibility effect. Optional original-source checks require the separately documented public source and any additional packages. Independent biological validation still requires [linked measurements, comparable views and reliable function](TASKS.md). See the [next evidence checks](NEXT.md) for the conditions that would change the recommendation.
