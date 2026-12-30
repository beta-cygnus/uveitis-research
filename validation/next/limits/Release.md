# Verification of the public Bristol package

**[Download the lab kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Bristol-Wave-Kit.zip) · [Research archive](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Bristol-Wave-Research.zip) · [Release page](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.30-waves) · [Tagged source](https://github.com/beta-cygnus/uveitis-research/tree/ba6656eeba21eff510591ec65c5072ff48157b85)**

Published 2026-12-30T05:46:08Z from `ba6656eeba21eff510591ec65c5072ff48157b85`. All eight anonymous downloads matched the tested files, published sizes and SHA-256 digests. Both archives were extracted again. The lab kit has 11 files and the research archive has 1,210, each with an additional checksum manifest. Every payload matched its manifest and the corresponding file at the tagged commit. Later documentation on the main branch records these checks.

## What passed

* All 81 commands ran from the downloaded research archive. The offline lab kit passed 144 Waves and 60 Peak layout cases including invalid input, online request detection and clearing records. The [performance comparison](https://github.com/beta-cygnus/uveitis-research/blob/ba6656eeba21eff510591ec65c5072ff48157b85/validation/next/limits/ReleaseTiming.md) covers the fixed 75-command subset.
* Nine earlier batches passed on a separate copy of the same revision. They include suites of 166, 42, 48 and 28 commands, two browser checks and three independent optimization checks. The contents of the tested copies were unchanged.
* All 179 task records have evidence links. The 19 tasks for the current analysis are complete, bringing the cumulative total to 176. The three external requirements remain open. Neither successful software tests nor the simulated amplitudes establish retinal recovery.

## Published file checksums

| File | Bytes | SHA-256 |
|---|---:|---|
| [Bristol-Limits-Graph.png](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Bristol-Limits-Graph.png) | 149,789 | `b41794936cdb25b74b96c69c1ee4dbc26eb862663e99c7e9c231e294607e62fb` |
| [Bristol-Wave-Kit.zip](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Bristol-Wave-Kit.zip) | 217,152 | `52bf631ee301639327dca08a146ddef89851d3b09e96fe7fb0195b5ae1231703` |
| [Bristol-Wave-Research.zip](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Bristol-Wave-Research.zip) | 3,680,516 | `c6ff28ceb50a8b7d4e9e3a6069c35330bf970384a18c29eb52c122c313543c05` |
| [Calibration.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Calibration.html) | 61,007 | `94dab7cbb80c307719aa14aec4164ba08f2338cb4f96793bd6e7d9d5060893ba` |
| [Peak.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Peak.html) | 36,146 | `773df23367c46232d86354dcfada6622e20d3d40d51b24dd9f81ba3813491e34` |
| [SameEye.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/SameEye.html) | 110,197 | `d19d39e942f11cb100e77dcbb4df8a45fafee9e09fc2701f5cd2d6e55ac72aff` |
| [Waves.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Waves.html) | 64,589 | `9a2babec0a359ada352fc07bc3790ac3c421fc9471bae0cb912ac3aa1656d030` |
| [Waves.pdf](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.30-waves/Waves.pdf) | 45,892 | `bc641ec04207cebd713d3a7e706530f783cabd4b1bd93f6f181537930f0a6519` |

## Public candidate before the final graph

**The public candidate was downloaded without credentials and checked before packaging.** The [checked source](https://github.com/beta-cygnus/uveitis-research/tree/d2814e9c1645a20fed38652efc0978448d2f450d) contains 1,209 files. The anonymous ZIP, Git archive and tracked inventory agreed on all file paths and every file byte. The release completion record and final graph are written after this check. A released package should always be compared with the commit named by its own tag.

### Reproduce the check

* Download the [candidate revision](https://github.com/beta-cygnus/uveitis-research/archive/d2814e9c1645a20fed38652efc0978448d2f450d.zip) or use a local checkout. Compare relative paths and contents after removing only the generated root directory. GitHub can repack ZIP metadata. The archive checksum below identifies this download.
* From the source folder open [the verification instructions](Checks.md). The combined run passed 81 commands, including the 75-command analysis and six additional checks. The companion worksheets cover 144 and 60 browser layout cases. Run [the timing verifier](ReleaseTiming.md) separately to check the 15 recorded runs.
* The lab kit contains the two new worksheets, two older comparison tools, a starting guide, three lab notes, a graph and two fictional input tables. The research archive contains the complete source. Each ZIP has its own SHA-256 manifest. Verify every payload path and hash after extraction, including the files in nested directories.
* Keep all local records separate from the public project. The downloadable examples contain no original Shayan eye linkage. [The three external questions](../../PLAN.md) stay open regardless of software checks.

Candidate commit `d2814e9c1645a20fed38652efc0978448d2f450d`. Anonymous source archive SHA-256 `a647bc838c30b101420cf023965a497b9529f1752c66b03b2fb748e318c6cc46`.

[Lab guide](../../../START-WAVES.md) · [Decision limits](README.md) · [Source record](recheck/README.md) · [Task history](../../../TASKS.md)
