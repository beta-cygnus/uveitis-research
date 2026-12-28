# Reproduce the profile and visibility analyses

**28 December 2026 UTC.** The [two-page handout](../../Profiles.pdf) and [walkthrough](../../Profiles.md) are for a discussion using examples. Extract the compact kit and open **Profile.html** or **Validation.html** locally. Replaying the analyses below requires the full project. Use a trusted copy outside any folder holding original records.

## Offline verification from the project root

| Scope | Current analyses and task graph | Core project |
|---|---|---|
| Python 3.11 or later, standard library | `python -B -S validation/leads/replay.py --python-only` · 28 commands | `python -B -S verify.py --python-only` · 154 |
| Add Node 18 or later | `python -B -S validation/leads/replay.py` · 30 | `python -B -S verify.py` · 162 |
| Add Playwright for Node and installed Chromium | `python -B -S validation/leads/replay.py --browser` · 31 | `python -B -S verify.py --browser` · 166 |

Both drivers accept `--list` to inspect the selected commands and `--jobs 1` to reduce concurrency. The default is four. Use `CHROME_PATH` for a local Chromium executable if needed and `NODE_PATH` for Playwright installed outside the project. Preserve LF endings. No paper, archive or dependency downloads occur during these checks.

* [Current replay](replay.py) covers nine source computations, 16 profile checks, the [16-task graph](../../Leads.svg), the [schedule certificate](../../parallel/LeadSchedule.md) and a [review driver](../../parallel/review_checks.py) with eight nested checks. The remaining three browser-mode commands compare two independent JavaScript entry points with Python and test the standalone page. The three direct Python suites contain 29 tests. The nested review driver counts as one command.
* [Core verification](../../verify.py) includes the earlier analyses, the two-visit report, the source register and a regression test for invalid `NONE` endpoints. It is separate from the new profile replay. The [previous release receipt](../Verification.md) records the older counts.
* Run `python -B -S parallel/kit_check.py PATH` to check a separately extracted compact kit against the form, fictional records and independent SQL report with and without ERGs. This command checks the two-visit component of the kit. [Profile page tests](../profiles/test-page.cjs) run against the identical browser file in the full project.

## What can be verified without a lab

A clean [public workbench snapshot](https://github.com/beta-cygnus/uveitis-research/tree/39dbab26faa4414cd05c82be70d0b3b5d4dd1dbc) matched all 662 tracked files. The core suite passed 166 commands with 257 unit tests and no failures in that copy. A subsequent local check added the [Chu group-curve example](chu/README.md) to the replay. That example is a mathematical construction at three selected strengths, separate from the external validation register.

The tests reuse published derivatives, hypothetical records, known examples and saved timing logs. See the [80-pair workload](../profiles/parallel/README.md) for an optional fresh trial. Optional original-file checks are described with the [Harvard figure](harvard/Reading.md), [Chu panel](chu/README.md), [rabbit direction comparison](../profiles/direction/README.md) and [two-wave comparison](../profiles/coupled/Rabbit.md). The source images, original workbook and site-held records are excluded.

Software checks cannot establish whether a published point corresponds to an eye, whether a grade was observed directly or whether a recorded amplitude passed quality review. The [three external questions](README.md) remain open.
