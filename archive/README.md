# Same-eye archive audit

**Does a recorded fall in vitreous grade coincide with a higher structural grade and a smaller ERG amplitude in the same eye?** Check the clear-to-clear intervals first. Then inspect improving visibility, loss of view and missing or unreliable ERG. A co-occurrence in readable images can motivate a masked review of existing records. This descriptive audit cannot distinguish newly visible damage from new damage, isolate the optical contribution to ERG, or establish treatment response.

Use directly observed grades only. Leave V blank if unverified. A clear or partial view requires an observed S. If the only S is filled from another date or its origin is unknown, retain the roster and stop this comparison until the original reading is available. Do not relabel a readable image as lost. Keep unknown quality and non-recordable ERGs separate in the source record. This format cannot distinguish them. Do not substitute zero or label an unverified trace good.

## Run locally

With Python 3.10+ and no extra packages, from this folder run

```sh
python -B archive.py synthetic.csv --schedule 0,7,14
python -B archive.py synthetic.csv --schedule 0,7,14 --v-drop 1 --s-rise 1 --erg-drop 20
python -B test_archive.py
```

**Fictional example only.** The first two commands are equivalent. Of 14 scheduled eye-intervals, 10 have complete imaging grades and six also have assessable ERG. Six show both grade changes. Three of those six have assessable ERG and two meet all three criteria, both in one animal. The three unknown ERG flags bring the most permissive count to five of the six. These numbers check arithmetic only.

Use a local CSV path in place of `synthetic.csv`. Success prints aggregate JSON to standard output. Invalid data produce an error and exit code 2. The tool makes no network requests and writes no files. Keep individual records and small aggregates private. Use unrelated animal codes only. This tool has no patient-data workflow.

## Before opening outcomes

* Fix one existing cohort, grading scheme, eligible eyes, visit schedule, structural modality, visibility rule and one absolute ERG amplitude measure with common units, waveform, adaptation and stimulus. Verify side and animal linkage from the records. Do not substitute bilateral means, combined-eye ERG, totals or align rows by position.
* Choose the thresholds and quality rules from prior work or a documented rationale. Defaults of at least 1 point down in vitreous grade, 1 point up in structure and 20% down in amplitude are examples. The ERG percentage has no validated clinical or biological meaning here. Integer options are 1–4 for each grade and 1–100 for ERG. Exploratory threshold changes should be identified as such.
* Supply the original schedule explicitly, even if a visit is missing from every file. Use the original ordered labels, such as `--schedule 0,7,28`. Only neighboring scheduled visits are paired. A missing middle observation blocks both intervals. Unequal gaps remain distinct in `by_interval`. No rates per day are calculated.
* Include each eligible eye for every scheduled visit, with missing rows as needed. The checker rejects duplicate or incomplete grids. It cannot detect an entirely omitted eye, animal or scheduled label. Compare with the source roster. Stop if the denominator, linkage, grading scale or visibility status is unknown.

## Input

Use this case-sensitive header exactly, followed by one row per animal, eye and visit in any order.

```csv
animal,eye,visit,vitreous,structure,visibility,reason,erg,erg_quality
```

Use plain ASCII, LF or CRLF line endings, optional final newline, no BOM, quotes, spaces, comments or blank lines. Maximum 5,000,000 bytes and 50,000 data rows. A blank means an empty field. Do not encode missing values as zeros.

| Field | Allowed values |
|---|---|
| animal | Stable case-sensitive pseudonym matching `[A-Za-z0-9][A-Za-z0-9_-]{0,31}` in full |
| eye | `L` or `R`. One or both eligible eyes can be represented. |
| visit | 0–999999, unsigned integer without leading zeros. Supply 2–128 strictly increasing schedule labels separated by commas. |
| vitreous, structure | Individual recorded grades V and S, each blank or one digit 0–4. Higher must mean more abnormal. |
| visibility, reason | Structural visibility recorded for this visit, using the table below. |
| erg | Nonnegative amplitude magnitude, 1–8 integer digits and optionally 1–6 decimals. Use a decimal point, no exponent or sign. Use zero only for an actual recorded zero. |
| erg_quality | `good` or `poor` requires a measured value. `missing` requires a blank. ERG can be present when imaging is absent. |

| visibility | V | S | reason |
|---|---|---|---|
| clear | optional | required | none |
| partial | optional | required | whiteout, detachment, technical or unknown |
| ungradable | optional | blank | whiteout, detachment, technical or unknown |
| missing | blank | blank | absent |

A partial view must still support a recorded structural grade. Retain V on an ungradable view only if independently interpretable and documented. Never infer visibility from V. Use `unknown` for an unknown cause of a known impaired view.

In [Bradley et al., Table 1](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2021.630022/full#T1), grade 5 denotes lost visibility. Enter a lost structural view as blank S with `ungradable` and the documented cause, or `unknown` if the cause is unspecified. Preserve the source code separately. Do not convert 5 to 4, 0 or an observed V. A visible grade 4 detachment is a different observation. The tool rejects numeric 5. A return from an ungradable view cannot count as a measured rise.

## JSON guide

Schema `same-eye-v1` records `schedule`, `thresholds` (`v_drop`, `s_rise`, `erg_drop`), and integer totals `animals`, `eyes`, `rows`. Other counts are **[observations, distinct animals]** within that category. Animals may contribute both eyes and multiple intervals. Animal counts overlap and must never be added across categories. Intervals are dependent, and animals with more observations contribute more intervals.

* `visits` counts individual eye-visits. The four visibility labels, six `reason_*` and three `erg_*` quality labels each partition the rows within their own family. Additional `v_blank`, `s_blank` and `erg_zero` count missing grades and all recorded amplitude zeros, including poor recordings.
* `all` counts scheduled eye-intervals. `by_interval` lists `start`, `end` and `counts` for each window. `by_visibility` splits the same intervals into `clear` and `partial` for unchanged views, `improved` for partial→clear, `worsened` for clear→partial and `unavailable` otherwise. A missing V can still occur in either clear or partial views.
* `by_window_view` intersects the two margins. Its entries list `start`, `end` and `by_visibility` in scheduled order. Each of the five visibility groups contains the interval keys below plus two comparison counts. This field extends v1 without changing the original counts.

| Interval keys | Interpretation |
|---|---|
| scheduled | All adjacent same-eye windows, including missing observations |
| imaging_missing, ungradable, v_blank, paired | Exclusive, in priority order. Either view missing, either ungradable, either V blank, or both V and S observed twice. |
| v_drop, s_rise, both | Among paired intervals, each threshold achieved and their intersection |
| erg_missing, erg_poor, erg_zero, assessable | Among paired intervals, exclusive in priority order. Either ERG missing, either poor, earlier amplitude zero, or two good measurements with positive earlier amplitude. |
| erg_drop | Among assessable intervals, 100 × (earlier − later) ≥ percentage × earlier, using exact decimal arithmetic |
| both_assessable, joint | Both grade changes among assessable intervals, then those also meeting the ERG criterion |
| both_unknown, joint_upper | Both grade changes but ERG unassessable. The upper count includes all of these plus observed joint events, counting each animal once in the union. |

Compare `joint` with `both_assessable` to describe co-occurrence given both grade changes and a reliable pair. Use `joint` and `joint_upper` over `both` to show sensitivity to assigning every unassessable ERG flag first negative, then positive. Report an empty denominator as unavailable. The positive assignment includes zero baselines as a deliberately permissive administrative bound. A relative fall from a true zero is undefined. This exercise does not recover missing amplitudes or bound events among lost imaging views. Large exclusions, absent clear pairs or concentration in a single animal weaken the case for follow-up.

## Compare within a scheduled window

Choose one comparison and a visibility rule before inspecting the results. For example, `by_window_view[0].by_visibility.clear` selects the first scheduled window with clear structural views at both ends. Both V and S must be observed twice for either denominator. Use the first count in each pair for window fractions.

| Same window and visibility | Denominator | S rises meeting the criterion |
|---|---|---|
| V decline reaches threshold | `v_drop` | `both` |
| V decline falls short, V stays level or V increases | `no_v_drop` | `s_rise_no_v_drop` |

The two additional keys appear only inside `by_window_view`. A blank grade enters neither group. Each count includes its own distinct animal total. One animal can contribute an eye to each group, so subtracting animal totals can give the wrong answer. These are descriptive comparisons, with no matching on starting grade or independent control arm.

**Fictional example.** At default thresholds, two clear pairs from 0→7 both meet the V criterion and one shows an S rise. There are no clear comparison pairs without a qualifying fall. From 7→14, two clear pairs have both grades available, neither meets the V criterion and one has an S rise. A third clear pair lacks V. Pooling would give 1/2 in each group, but the groups come from different visits. Neither window supports the intended comparison. Report it as unavailable.
