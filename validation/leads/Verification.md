# Reproduce the profile and visibility analyses

**28 December 2026 UTC.** The [two-page handout](../../Profiles.pdf) and [walkthrough](../../Profiles.md) are for a discussion using examples. Extract the current compact kit and start with [the mouse example](../../START-HERE.md). The earlier profile release below included **Profile.html** and **Validation.html**. Replaying the analyses below requires the full project. Use a trusted copy outside any folder holding original records.

[Current mouse release and checksums](../profiles/mouse/Checks.md) · [Compact kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Bristol-Same-Eye-Kit.zip) · [Full project](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-mouse/Bristol-Same-Eye.zip)

## Verified profile release before the mouse study

On 28 December 2026 at 10:14:54 UTC, [v2026.12.28-profiles](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-profiles) was published from [c1c5177e](https://github.com/beta-cygnus/uveitis-research/tree/c1c5177e11d8b2caaf0ec2f22f251c2f7c8b5947). An anonymous check confirmed the owner, tag, latest-release listing and all six downloads. Both ZIPs matched their SHA-256 manifests and the public Git source. The kit has 17 files plus a manifest. The full project has 669 files plus a manifest.

The **downloaded** full project passed all 166 core commands and 257 unit tests, plus all 31 supplemental commands in that version including 29 tests across three direct suites. Both suites also passed on the anonymous source archive. The extracted kit passed checks of the form and fictional tables against an independent SQL calculation. The two-visit page opened at four widths and accepted the fictional files with and without ERGs. Clearing the form removed the output. No remote requests were observed. The profile page in the full project is byte-identical to the standalone download and kit copy.

The release checks parsed 157 CSVs, all JSON and SVG files, 124 registered task outputs and local targets of 1,545 Markdown, 43 HTML and 25 PDF links. External website availability and biological validity require separate checks.

| Download | Bytes | SHA-256 |
|---|---:|---|
| [Bristol-Lead-Graph.png](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-profiles/Bristol-Lead-Graph.png) | 152,030 | `1c6e0e36b067bd97573be2d1a5ec3948fb7a514b329512a1c5dc8b7d551de1a0` |
| [Bristol-Optics-Kit.zip](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-profiles/Bristol-Optics-Kit.zip) | 145,115 | `0857716359671b2a7ac78b35a92f7a7cdb4e8145c29f663fbdc5a3678cb0b001` |
| [Bristol-Optics.zip](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-profiles/Bristol-Optics.zip) | 2,180,412 | `3a6505b828f0a9c9a657b8a9edc861f583dfbd9738459e44c71d5577026aab8b` |
| [Profile.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-profiles/Profile.html) | 60,129 | `b9c755500fa8e747187a818af3b46f55ece32298de042307a8406d709c5f7223` |
| [Profiles.pdf](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-profiles/Profiles.pdf) | 49,448 | `dfd7541f541c2f531d7e4cc8cd74cb71132ac8ff71138d6ea5c6c885bccfe2c2` |
| [Validation.html](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-profiles/Validation.html) | 82,910 | `9b2f20cb7edd21ea203f1153b0bc03f6a98001f179d7e1b5b26d4ba1805984a2` |

## Offline verification from the project root

The current version adds the [mouse control calculations and browser check](../profiles/mouse/Checks.md) to the profile release. This brings the full supplemental suite from 31 to 42 commands.

| Scope | Current analyses and task graph | Core project |
|---|---|---|
| Python 3.11 or later, standard library | `python -B -S validation/leads/replay.py --python-only` · 38 commands | `python -B -S verify.py --python-only` · 154 |
| Add Node 18 or later | `python -B -S validation/leads/replay.py` · 40 | `python -B -S verify.py` · 162 |
| Add Playwright for Node and installed Chromium | `python -B -S validation/leads/replay.py --browser` · 42 | `python -B -S verify.py --browser` · 166 |

Both drivers accept `--list` to inspect the selected commands and `--jobs 1` to reduce concurrency. The default is four. Use `CHROME_PATH` for a local Chromium executable if needed and `NODE_PATH` for Playwright installed outside the project. Preserve LF endings. No paper, archive or dependency downloads occur during these checks.

* [Current replay](replay.py) covers nine source computations, 25 profile and mouse checks, the [combined graph](../../Mouse.svg), the [16-task graph](../../Leads.svg), the [schedule certificate](../../parallel/LeadSchedule.md) and a [review driver](../../parallel/review_checks.py) with eight nested checks. The remaining four browser-mode commands compare two JavaScript calculations with Python and exercise both standalone pages. The three direct Python suites contain 29 tests. The nested review driver counts as one command.
* [Core verification](../../verify.py) includes the earlier analyses, the two-visit report, the source register and a regression test for invalid `NONE` endpoints. It is separate from the new profile replay. The [previous release receipt](../Verification.md) records the older counts.
* Run `python -B -S parallel/kit_check.py PATH` to check a separately extracted compact kit against the form, fictional records and independent SQL report with and without ERGs. This command checks the two-visit component of the kit. [Profile page tests](../profiles/test-page.cjs) run against the identical browser file in the full project.

## What can be verified without a lab

A clean [public workbench snapshot](https://github.com/beta-cygnus/uveitis-research/tree/39dbab26faa4414cd05c82be70d0b3b5d4dd1dbc) matched all 662 tracked files. The core suite passed 166 commands with 257 unit tests and no failures in that copy. A subsequent local check added the [Chu group-curve example](chu/README.md) to the replay. That example is a mathematical construction at three selected strengths, separate from the external validation register.

The tests reuse published derivatives, hypothetical records, known examples and saved timing logs. See the [80-pair workload](../profiles/parallel/README.md) for an optional fresh trial. Optional original-file checks are described with the [Harvard figure](harvard/Reading.md), [Chu panel](chu/README.md), [rabbit direction comparison](../profiles/direction/README.md) and [two-wave comparison](../profiles/coupled/Rabbit.md). The source images, original workbook and site-held records are excluded.

Software checks cannot establish whether a published point corresponds to an eye, whether a grade was observed directly or whether a recorded amplitude passed quality review. The [three external questions](README.md) remain open.
