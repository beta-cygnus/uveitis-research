# Bristol archive release

[Versioned release and checksums](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-archive) · [Five-minute guide](../../START-HERE.md) · [Current dependencies](../../SameEye.svg) · [Research updates](../../UPDATES.md)

## What to open

| Download | Contents |
|---|---|
| [Review kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/Bristol-Archive-Kit.zip) | Extract the small ZIP and open SameEye.html. Includes the two-page brief, supporting offline tools, example and blank files. |
| [Complete project](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/Bristol-Archive-Research.zip) | Project snapshot, code, sources, tests and dependency graph. Original image volumes and private records are not included. |
| [SameEye.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/SameEye.html) · [SameEye.pdf](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/SameEye.pdf) | Six local views, including the archive calculator, and the print discussion note. |
| [Task graph](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/Bristol-Same-Eye-Graph.png) | Raster copy of the checked [vector graph](../../SameEye.svg). The three external questions have separate evidence requirements. |
| [Mouse.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/Mouse.html) · [Profile.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/Profile.html) · [Validation.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-archive/Validation.html) | Earlier control, response and two-visit tools retained for separate questions. |

## Independent download check

The [first browser build](https://github.com/beta-cygnus/uveitis-research/tree/d15e0380a8bf82a7a12fb85c717670df10108756) matched the anonymous GitHub archive across 849 tracked files. The [release candidate](https://github.com/beta-cygnus/uveitis-research/tree/b314d07e9e348a18256f8ac267fd24e86a89d95a) matched all 860 files after adding the fixed-marker check, the two-page note, timing records and edited guidance. The release adds this record and updates task status and links. These candidate counts do not describe the later tag.

Checks on the second clean download included all of the following.

- The [48-command review](Checks.md) passed, including the Python and JavaScript review tools. The [separate timing verification](parallel/Batch.md) recomputes each comparison from the saved data.
- The offline browser test passed 35 layouts, ordinary and invalid inputs, both local templates and removal of stale results. Its test context reported no unsolicited network traffic or persistent values in browser local or session storage.
- The [main historical suite](../../verify.py) passed 166 commands with 257 unit tests. The [supplemental suite](../leads/replay.py) passed 42 commands including 29 tests in its three direct Python suites. Some calculations recur across suites. Counts are not independent observations.
- The package check parsed the candidate's 199 CSVs, verified the tracked files against a separate anonymous source download, checked internal file links, opened all four PDF files and checked the task dependencies. Both pages of the new PDF received a visual review.

## Verify a copy

Compare each download's SHA-256 with the [release notes](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-archive). Both ZIPs contain a SHA256SUMS.txt manifest for their contents. From the extracted full project run

```text
python -B -S validation/next/replay.py --node
python -B -S validation/next/parallel/batch.py
```

The [browser instructions](tool/README.md) cover the optional Playwright check. The full project also includes [source limitations](Search.md) and [licensing information for the Bristol counts](planes/README.md). A passing build verifies calculations on the packaged inputs. It supplies no new expert annotation, disease outcome or investigator approval.
