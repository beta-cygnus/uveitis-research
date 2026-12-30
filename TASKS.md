# Bristol · Retrospective comparisons in the same eye

**2026-12-30 10:02 UTC** · 14 of 17 complete · 2 active · 1 planned · 0 of 3 external requirements met.

[Current graph](Retrospective.svg) · [Review criteria](validation/PLAN.md) · [Study plan](validation/retrospective/Plan.md) · [Supplement](validation/retrospective/shayan/README.md) · [Assignment unit](validation/retrospective/Assignment.md) · [Register](tasks.csv) · [Updates](UPDATES.md)

This register has 190 completed tasks and 3 external entries among 196 records. Earlier entries appear below as dated history.

Q1 needs separate expert ratings of inflammation and injury at both visits. Q2 needs independently masked visibility assessments of comparable fields. Q3 needs qualified absolute ERGs repeated in those same eyes. A different species or cohort can test a method without satisfying this joint target.

The publisher supplement supplies no eye key. The paper reports one cage assigned to each diet. Repeat measurements can check an observed trajectory but cannot separate the two cages from the diets.

~~~mermaid
flowchart LR
    U12["Earlier release"]:::done
    RA01["RA01 · Define the retrospective comparison"]:::done
    U12 --> RA01
    RA02["RA02 · Recover the Shayan supplement"]:::done
    RA01 --> RA02
    RA03["RA03 · Test an independent graded series"]:::done
    RA01 --> RA03
    RA04["RA04 · Reproduce paired ERG results"]:::done
    RA01 --> RA04
    RA05["RA05 · Identify the assignment unit"]:::done
    RA01 --> RA05
    RA06["RA06 · Recheck the publisher figures"]:::done
    RA02 --> RA06
    RA07["RA07 · Check visibility and missing views"]:::done
    RA03 --> RA07
    RA08["RA08 · Test completeness of the ERG and OCT join"]:::done
    RA04 --> RA08
    RA09["RA09 · Compare dark and light responses"]:::done
    RA05 --> RA09
    RA10["RA10 · Screen independent preclinical records"]:::done
    RA06 --> RA10
    RA11["RA11 · Recheck the three evidence requirements"]:::done
    RA07 --> RA11
    RA08 --> RA11
    RA10 --> RA11
    RA12["RA12 · Check linked preclinical responses"]:::done
    RA05 --> RA12
    RA13["RA13 · Test individual mouse influence"]:::done
    RA09 --> RA13
    RA14["RA14 · Build a retrospective review for Bristol"]:::done
    RA05 --> RA14
    RA07 --> RA14
    RA08 --> RA14
    RA15["RA15 · Check the independent calculations"]:::active
    RA11 --> RA15
    RA12 --> RA15
    RA13 --> RA15
    RA14 --> RA15
    RA16["RA16 · Decide which Bristol question to take forward"]:::active
    RA11 --> RA16
    RA12 --> RA16
    RA13 --> RA16
    RA14 --> RA16
    RA17["RA17 · Verify the public handoff"]:::planned
    RA15 --> RA17
    RA16 --> RA17
    classDef done fill:#d9f2ea,color:#165348,stroke:#66b3a5
    classDef active fill:#ddebff,color:#123755,stroke:#3892d7
    classDef planned fill:#edf2f6,color:#293d4b,stroke:#b0bfce
~~~

| Task | State | Role | Result needed | Inputs |
|---|---|---|---|---|
| RA01 | done | Lead | **[Define the retrospective comparison](validation/retrospective/Plan.md)** · Separate full validation from narrower archival tests. | U12 |
| RA02 | done | Sources | **[Recover the Shayan supplement](validation/retrospective/shayan/README.md)** · Confirm title, contents and attachments. | RA01 |
| RA03 | done | Grading | **[Test an independent graded series](validation/retrospective/grades/README.md)** · Resolve pairing, denominators and change directions. | RA01 |
| RA04 | done | Function | **[Reproduce paired ERG results](validation/retrospective/erg/README.md)** · Check eye keys and reproduce reported statistics. | RA01 |
| RA05 | done | Lead | **[Identify the assignment unit](validation/retrospective/Assignment.md)** · Reconcile the allocation, analysis and stated limitation. | RA01 |
| RA06 | done | Sources | **[Recheck the publisher figures](validation/retrospective/shayan/Figures.md)** · Compare display versions and any eye linkage. | RA02 |
| RA07 | done | Grading | **[Check visibility and missing views](validation/retrospective/Visibility.md)** · Preserve exclusions and independently rated fields. | RA03 |
| RA08 | done | Function | **[Test completeness of the ERG and OCT join](validation/retrospective/Coverage.md)** · Compare the full roster to matched and complete rows. | RA04 |
| RA09 | done | Lead | **[Compare dark and light responses](validation/retrospective/Adaptation.md)** · Directly compare the reported changes and sensitivity to scaling. | RA05 |
| RA10 | done | Sources | **[Screen independent preclinical records](validation/retrospective/Search.md)** · Record actual fields, study overlap and limits. | RA06 |
| RA11 | done | Grading | **[Recheck the three evidence requirements](validation/retrospective/Evidence.md)** · Assess all three criteria in each independent source. | RA07 RA08 RA10 |
| RA12 | done | Function | **[Check linked preclinical responses](validation/retrospective/Animal.md)** · Compare raw and relative changes within keyed right eyes. | RA05 |
| RA13 | done | Methods | **[Test individual mouse influence](validation/retrospective/Influence.md)** · Check whether an admissible bilateral deletion changes the direction. | RA09 |
| RA14 | done | Lead | **[Build a retrospective review for Bristol](validation/retrospective/Use.md)** · Run a local comparison with explicit eligibility, weights and exclusions. | RA05 RA07 RA08 |
| RA15 | active | Methods | **Check the independent calculations** · Replay the public results and test the tool on withheld cases. | RA11 RA12 RA13 RA14 |
| RA16 | active | Lead | **Decide which Bristol question to take forward** · Give one bounded use case and stopping rule. | RA11 RA12 RA13 RA14 |
| RA17 | planned | Release | **Verify the public handoff** · Test the exact public download and retain the three open questions unless met. | RA15 RA16 |

---

## Previous 19-task study

**2026-12-30 05:42 UTC** · 19 of 19 complete · 0 active · 0 planned. Three external validation questions remain open.

[Current graph](Limits.svg) · [Current analysis](validation/next/limits/README.md) · [Complete task table](tasks.csv) · [Lab guide](START-WAVES.md) · [Data requirements](validation/PLAN.md)

```mermaid
flowchart LR
    K09["K09 · Recording analysis"]:::done
    U01["U01 · Set the decision criteria"]:::done
    K09 --> U01
    U03["U03 · Look for measured gain"]:::done
    U01 --> U03
    U04["U04 · Measure trough sensitivity"]:::done
    U01 --> U04
    U05["U05 · Revisit the three gaps"]:::done
    U01 --> U05
    U06["U06 · Test the published comparison"]:::done
    U01 --> U06
    U02["U02 · Check the Shayan records"]:::done
    U01 --> U02
    U07["U07 · Test independent recordings"]:::done
    U03 --> U07
    U04 --> U07
    U08["U08 · Stress the gain assumptions"]:::done
    U06 --> U08
    U03 --> U08
    U14["U14 · Test scan coverage in Bristol"]:::done
    U05 --> U14
    U11["U11 · Check the schedule"]:::done
    U06 --> U11
    U08 --> U11
    U13["U13 · Use one gain for both waves"]:::done
    U07 --> U13
    U08 --> U13
    U17["U17 · Recheck access and new records"]:::done
    U02 --> U17
    U05 --> U17
    U18["U18 · Check a Bristol ERG precedent"]:::done
    U14 --> U18
    U15["U15 · Make a local decision check"]:::done
    U13 --> U15
    U18 --> U15
    U16["U16 · Extend to every control split"]:::done
    U13 --> U16
    U19["U19 · Test signed signals and edge cases"]:::done
    U08 --> U19
    U09["U09 · Verify numerical claims"]:::done
    U04 --> U09
    U15 --> U09
    U02 --> U09
    U16 --> U09
    U19 --> U09
    U10["U10 · Evaluate value for Bristol"]:::done
    U14 --> U10
    U15 --> U10
    U04 --> U10
    U02 --> U10
    U17 --> U10
    U18 --> U10
    U16 --> U10
    U12["U12 · Verify the public package"]:::done
    U09 --> U12
    U10 --> U12
    U11 --> U12
    classDef done fill:#e3f4ef,color:#0c5049,stroke:#8fc7bb
    classDef active fill:#e4f0ff,color:#12559e,stroke:#90b8e4
    classDef planned fill:#ffffff,color:#415a6d,stroke:#bdcfdc
```

### Evidence still needed

[Reviewed 30 December 2026](validation/next/limits/recheck/README.md) · Shayan remains the first lead. Q1–Q3 require independent records with the same animal, eye, visit and measure. None of the simulations close these gaps.

| Open | What would count |
|---|---|
| Q1 · Inflammation and injury | Separate expert assessments of inflammation and structural damage at both visits. |
| Q2 · Visibility | Masked field grades and comparable coverage at both visits. |
| Q3 · Function | Accepted absolute ERGs linked to the same eyes, with matched settings, trace quality, reference and repeat records. |

**Parallel work when an eligible archive appears.** Shayan remains the first named lead. Confirm the eligible animal, side, visit, test and accepted trace identifiers before any cross-table join. Then allocate the four available slots together. Keep the reviews independent of each other's conclusions until all four have recorded their coverage.

| Slot | Work with existing records | Output before combining results |
|---|---|---|
| Lead | Verify the roster, visit timing, missing records and analysis weights | Complete eligible denominator and exclusions |
| Grading | Q1 · Check independent inflammation and injury assessments | Two grades per eye at each matched visit, with reader provenance |
| Imaging | Q2 · Check field overlap and masked visibility | Comparable and ungradable fields by visit |
| Methods | Q3 · Check accepted absolute ERGs and repeat quality | Waveform membership, gain and marking limits, and qualified pairs |

Only combine the subset with verified common keys and report all exclusions from the original roster. Fall back to individual evidence questions if linkage fails. A missing archive is a data dependency and will not be resolved by another simulation. [Why four slots](validation/next/limits/speedreview/README.md) · [What faster ordering can still save](validation/next/limits/ReleaseTiming.md#how-much-more-could-ordering-alone-save)

### Current acceptance checks

- [x] U09 · [Independent profile checker](validation/next/limits/profilecheck/README.md)
- [x] U09 · [Week 10 and gain stability](validation/next/limits/third/README.md)
- [x] U09 · [Repeat records and uncertain links](validation/next/limits/intraday/Matching.md)
- [x] U09 · [Original 56-command timing](validation/next/limits/Queue.md)
- [x] U09 · [Check the four-pixel Mdx case](validation/next/limits/third/Edge.md)
- [x] U09 · [Independent peak error and control sides](validation/next/limits/third/Peak.md)
- [x] U09 · [Replay alternative trial sets](validation/next/limits/third/peakmarks/README.md)
- [x] U12 · [Check the companion worksheet and independent proof](validation/next/limits/threshold/README.md)
- [x] U12 · [Time the expanded verification suite](validation/next/limits/ReleaseTiming.md)
- [x] U10 · [Bristol decision](validation/next/limits/bristol/Decision.md)
- [x] U10 · [Four-cell archive comparison](validation/next/limits/Background.md)
- [x] U12 · [Verification of downloads](validation/next/limits/Release.md)

The [four-cell question](validation/next/limits/BackgroundPlan.md) is conditional on existing comparator groups. These checks belong to their parent tasks. The three external questions require independent evidence.

### All tasks

| Task | Status | Evidence | Prerequisites |
|---|---|---|---|
| U01 | done | **[Set the decision criteria](validation/next/limits/PLAN.md)** · Name the reported outcome and the conditions that would change a lab decision. | K09 |
| U03 | done | **[Look for measured gain](validation/next/limits/Gain.md)** · Distinguish electrical calibration from contact and biological variability. | U01 |
| U04 | done | **[Measure trough sensitivity](validation/next/limits/markers/README.md)** · Compare readings of an independent stored waveform and check units. | U01 |
| U05 | done | **[Revisit the three gaps](validation/next/limits/evidence/README.md)** · Check the other leads and independent series against the criteria. | U01 |
| U06 | done | **[Test the published comparison](validation/next/limits/Contrast.md)** · Bound the dark response contrast after removing a shared trough. | U01 |
| U02 | done | **[Check the Shayan records](validation/next/limits/shayan/README.md)** · Verify public files, marker definitions and limits on the examples. | U01 |
| U07 | done | **[Test independent recordings](validation/next/limits/repeat/README.md)** · Show what actual repeat measurements can constrain. | U03 U04 |
| U08 | done | **[Stress the gain assumptions](validation/next/limits/Bounds.md)** · Find recording differences needed to erase the group comparison. | U06 U03 |
| U14 | done | **[Test scan coverage in Bristol](validation/next/limits/fit/README.md)** · Use fixed positions across the eligible archive and count exceptions. | U05 |
| U11 | done | **[Check the schedule](validation/next/limits/Schedule.md)** · Prove a feasible allocation and compare predicted and actual run times. | U06 U08 |
| U13 | done | **[Use one gain for both waves](validation/next/limits/Joint.md)** · Check a single explanation against both contrasts. | U07 U08 |
| U17 | done | **[Recheck access and new records](validation/next/limits/recheck/README.md)** · Document any source change and identify which questions it could answer. | U02 U05 |
| U18 | done | **[Check a Bristol ERG precedent](validation/next/limits/clinic/README.md)** · Test what a Bristol archive could resolve and what would duplicate prior work. | U14 |
| U15 | done | **[Make a local decision check](validation/next/limits/Use.md)** · Enable a lab to test two measured groups without uploading data. | U13 U18 |
| U16 | done | **[Extend to every control split](validation/next/limits/Population.md)** · Compare the common two-wave test with separate endpoints. | U13 |
| U19 | done | **[Test signed signals and edge cases](validation/next/limits/sign/README.md)** · Verify a counterexample and independent calculator cases. | U08 |
| U09 | done | **[Verify numerical claims](validation/next/limits/Checks.md)** · Reproduce the bounds and challenge the assumptions. | U04 U15 U02 U16 U19 |
| U10 | done | **[Evaluate value for Bristol](validation/next/limits/README.md)** · Show an actionable use and when to stop. | U14 U15 U04 U02 U17 U18 U16 |
| U12 | done | **[Verify the public package](validation/next/limits/Release.md)** · Check the release against the public commit. | U09 U10 U11 |

Four slots are available. With fixed owners, the lead must complete U03 and U06 in sequence. A replay can assign U06 to Methods, run U03–U06 together and then start U02 alongside U07, U08 and U14. That takes seven equal stages instead of eight. U01 → U03 → U07 → U13 → U15 → U09 → U12 is a longest path. [Measured queue speedup](validation/next/limits/ReleaseTiming.md) covers 75 local checks. Four workers took 24.66 seconds against 73.21 for one. [Simulation speedup](validation/next/limits/Batch.md) covers a separate calculation. The [schedule](validation/next/limits/Schedule.md) uses equal durations. Actual research time was not measured.

## Previous recording analysis

**2026-12-28 22:22 UTC** · 9 of 9 complete · 0 active · 0 planned. The archived 20 tasks are complete. Three external validation questions remain open.

[Recording kit](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28-recording/Bristol-Recording-Kit.zip) · [Current graph](Calibration.svg) · [Current analysis](validation/next/calibration/README.md) · [Complete task table](tasks.csv) · [Archive kit](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28-archive) · [Data requirements](validation/PLAN.md)

```mermaid
flowchart LR
    N14["N14 · Verified archive kit"]:::done
    K01["K01 · Define recording model"]:::done
    N14 --> K01
    K02["K02 · Bound single-visit offsets"]:::done
    K01 --> K02
    K03["K03 · Test joint assignments"]:::done
    K01 --> K03
    K04["K04 · Use verified paired traces"]:::done
    K01 --> K04
    K05["K05 · Check explicit fits"]:::done
    K01 --> K05
    K06["K06 · Test longitudinal conflict"]:::done
    K02 --> K06
    K03 --> K06
    K05 --> K06
    K08["K08 · Verify the expanded graph"]:::done
    K03 --> K08
    K07["K07 · Reassess practical value"]:::done
    K04 --> K07
    K06 --> K07
    K09["K09 · Check the published work"]:::done
    K07 --> K09
    K08 --> K09
    classDef done fill:#e3f4ef,color:#0c5049,stroke:#8fc7bb
    classDef active fill:#e4f0ff,color:#12559e,stroke:#90b8e4
    classDef planned fill:#ffffff,color:#415a6d,stroke:#bdcfdc
```

| Task | Status | Evidence | Prerequisites |
|---|---|---|---|
| K01 | done | **[Define recording model](validation/next/calibration/PLAN.md)** · Specify the bounds and the eye-level assumptions. | N14 |
| K02 | done | **[Bound single-visit offsets](validation/next/calibration/Offset.md)** · Check the minimum reference movement with unrestricted gain. | K01 |
| K03 | done | **[Test joint assignments](validation/next/calibration/solve.py)** · Vary finite bounds and keep each eye’s starting ratio fixed. | K01 |
| K04 | done | **[Use verified paired traces](validation/next/calibration/observed/README.md)** · Test a common scale on the eleven measured right-eye pairs. | K01 |
| K05 | done | **[Check explicit fits](validation/next/calibration/verify.py)** · Independently verify parameters, positive amplitudes and marker use. | K01 |
| K06 | done | **[Test longitudinal conflict](validation/next/calibration/Linked.md)** · Exhibit a contradiction or a verified compatible assignment. | K02 K03 K05 |
| K08 | done | **[Verify the expanded graph](validation/next/calibration/Schedule.md)** · Check dependencies and the extra degree of parallelism. | K03 |
| K07 | done | **[Reassess practical value](validation/next/calibration/README.md)** · Say what the laboratory could rule out and what remains unknown. | K04 K06 |
| K09 | done | **[Check the published work](validation/next/calibration/Checks.md)** · Reproduce the new calculations and public release receipts. | K07 K08 |

Four parts can start together after K01. K06 requires the bound, search and independent verifier. The chain K01 → K03 → K06 → K07 → K09 takes five equal stages. A four-worker schedule attains five. This is a model of dependencies. The [measured worker speedups](validation/next/parallel/README.md) apply to the software.

## Prior release · Shayan and independent repeat measurements

**2026-12-28 21:30 UTC** · 20 of 20 complete · 0 active · 0 planned · three external questions open.
[Current task graph](SameEye.svg) · [Performance checks](validation/next/parallel/README.md)

[Analysis decisions](validation/next/PLAN.md) · [Minipig addition](validation/next/pig/PLAN.md) · [Validation requirements](validation/PLAN.md) · [Prior graph](Mouse.svg) · [All dependencies](tasks.csv)

The four initial checks cover Shayan, the two repository leads, the Zhang reports and independent same-eye records. Each can continue separately as sources are located. The arrows show prerequisites for each deliverable. The linkage check uses the rat readings and audited minipig profiles. The performance measurement uses the minipig solver. The three evidence questions stay open until an eligible series is verified.

```mermaid
flowchart LR
    W7["W7 · Mouse release"]:::done
    N01["N01 · Fix the questions"]:::done
    W7 --> N01
    N02["N02 · Check Shayan"]:::done
    N01 --> N02
    N03["N03 · Inspect two deposits"]:::done
    N01 --> N03
    N04["N04 · Resolve Zhang overlap"]:::done
    N01 --> N04
    N05["N05 · Find independent eyes"]:::done
    N01 --> N05
    N06["N06 · Test thickness selection"]:::done
    N01 --> N06
    N07["N07 · Read rat repeats"]:::done
    N01 --> N07
    N15["N15 · Match terminal tissue"]:::done
    N01 --> N15
    N16["N16 · Link recorded eyes"]:::done
    N01 --> N16
    N17["N17 · Check trace markers"]:::done
    N01 --> N17
    N08["N08 · Hide and restore keys"]:::done
    N05 --> N08
    N07 --> N08
    N16 --> N08
    N17 --> N08
    N09["N09 · Challenge thickness bounds"]:::done
    N06 --> N09
    N10["N10 · Perturb paired responses"]:::done
    N07 --> N10
    N18["N18 · Test changes in light"]:::done
    N15 --> N18
    N16 --> N18
    N17 --> N18
    N19["N19 · Trace four right eyes"]:::done
    N01 --> N19
    N20["N20 · Bound changes in detection"]:::done
    N19 --> N20
    N11["N11 · Cross-check simulations"]:::done
    N08 --> N11
    N09 --> N11
    N10 --> N11
    N18 --> N11
    N20 --> N11
    N12["N12 · Reassess impact"]:::done
    N02 --> N12
    N03 --> N12
    N04 --> N12
    N11 --> N12
    N13["N13 · Verify parallel speed"]:::done
    N10 --> N13
    N18 --> N13
    N14["N14 · Publish verified kit"]:::done
    N12 --> N14
    N13 --> N14
    classDef done fill:#e3f4ef,color:#0c5049,stroke:#8fc7bb
    classDef active fill:#e4f0ff,color:#12559e,stroke:#90b8e4
    classDef planned fill:#ffffff,color:#415a6d,stroke:#bdcfdc
```

| Task | Status | Evidence | Prerequisites |
|---|---|---|---|
| N01 | done | **[Fix the questions](validation/next/PLAN.md)** · State which records could change the Bristol decision and why. | W7 |
| N02 | done | **[Check Shayan](validation/next/shayan/README.md)** · Search the primary data trail and test the common trough and gain explanations. | N01 |
| N03 | done | **[Inspect two deposits](validation/next/repositories/README.md)** · Reconcile Harvard metadata and the linked Crabtree supplement with both reports. | N01 |
| N04 | done | **[Resolve Zhang overlap](validation/next/zhang/README.md)** · Check the journal and SPIE records for cohort overlap and accessible original data. | N01 |
| N05 | done | **[Find independent eyes](validation/next/Search.md)** · Search for actual repeat records and report what the best ones identify. | N01 |
| N06 | done | **[Test thickness selection](validation/next/selection/README.md)** · Bound persistent b-wave losses in eyes near baseline thickness. | N01 |
| N07 | done | **[Read rat repeats](validation/next/tang/README.md)** · Check source, wave conventions, repeat intervals and absolute readings in Tang. | N01 |
| N15 | done | **[Match terminal tissue](validation/next/pig/Source.md)** · Identify which terminal observations can legitimately be associated with repeated ERGs. | N01 |
| N16 | done | **[Link recorded eyes](validation/next/pig/extract.py)** · Verify side, time, units and stimulus labels in the minipig report archive. | N01 |
| N17 | done | **[Check trace markers](validation/next/pig/audit/README.md)** · Compare tabulated values with visible marker timing and polarity. | N01 |
| N08 | done | **[Hide and restore keys](validation/next/linkage/README.md)** · Measure the consequences of removing labels from real same-eye data. | N05 N07 N16 N17 |
| N09 | done | **[Challenge thickness bounds](validation/next/selection/check.py)** · Independently challenge the limits and check one missing link. | N06 |
| N10 | done | **[Perturb paired responses](validation/next/repeat/README.md)** · Compare new and pre-existing flags across imposed decreases and reading errors. | N07 |
| N18 | done | **[Test changes in light](validation/next/pig/README.md)** · Challenge a shift and scale explanation against real repeated six-step responses. | N15 N16 N17 |
| N19 | done | **[Trace four right eyes](validation/next/eyes/README.md)** · Verify the same-eye EAU table, masked assessments and ambiguities in the paper. | N01 |
| N20 | done | **[Bound changes in detection](validation/next/eyes/Detection.md)** · Calculate the visibility or field change needed to explain two recorded rises. | N19 |
| N11 | done | **[Cross-check simulations](validation/next/Checks.md)** · Independently verify arithmetic and source interpretations, including failures. | N08 N09 N10 N18 N20 |
| N12 | done | **[Reassess impact](validation/next/README.md)** · State separately what an archive review can test and which questions remain open. | N02 N03 N04 N11 |
| N13 | done | **[Verify parallel speed](validation/next/parallel/README.md)** · Check the schedule and Amdahl prediction against measured numerical work. | N10 N18 |
| N14 | done | **[Publish verified kit](validation/next/Verification.md)** · Replay clean published code, verify the deliverables and publish the handoff. | N12 N13 |

## How much parallel work fits?

For equal-duration tasks the minimum is **20, 11, 9 and 7 stages** on one through four workers. N01 and N14 each run alone. Two workers need at least nine stages between them, and four need at least five, to handle eighteen tasks. On three workers six intermediate stages cannot suffice since only N12 and N13 can finish last in that set. Each minimum is attained below. Durations are hypothetical. These are scheduling limits, separate from elapsed work or measurements of the software.

| Workers | Stages between N01 and N14, in order |
|---|---|
| 1 | Table order |
| 2 | 05 06 → 07 15 → 16 17 → 08 09 → 10 18 → 02 19 → 03 20 → 04 11 → 12 13 |
| 3 | 15 16 17 → 05 06 07 → 08 09 10 → 18 02 19 → 20 03 04 → 11 13 → 12 |
| 4 | 05 06 07 19 → 15 16 17 20 → 08 09 10 18 → 11 02 03 04 → 12 13 |

## Earlier mouse control and sensitivity check

**2026-12-28 10:31 UTC** · 7 of 7 complete · 0 active · 0 planned · three external questions open.

[Previous 23-task graph](Mouse.svg) · [Test plan](validation/profiles/mouse/PLAN.md) · [Previous 16 tasks](Leads.svg) · [Evidence needed](validation/leads/README.md) · [All dependencies](tasks.csv)

The new tasks test transfer from rabbit to mouse measurement controls and sensitivity to a known digital signal change. W1 precedes the outcome calculation. Source inspection and preparation of the independent methods began in parallel. No scores or ERG crosswalks from a uveitis archive are inferred.

```mermaid
flowchart LR
    L12["L12 · Profiles release"]:::done
    W1["W1 · Fix the mouse test"]:::done
    L12 --> W1
    W2["W2 · Recover control profiles"]:::done
    W1 --> W2
    W3["W3 · Check the endpoint"]:::done
    W1 --> W3
    W4["W4 · Solve independently"]:::done
    W1 --> W4
    W5["W5 · Test the profile solver"]:::done
    W1 --> W5
    W6["W6 · Compare measured and simulated peaks"]:::done
    W2 --> W6
    W3 --> W6
    W4 --> W6
    W5 --> W6
    W7["W7 · Check and publish"]:::done
    W6 --> W7
    classDef done fill:#e3f4ef,color:#0c5049,stroke:#8fc7bb
    classDef active fill:#e4f0ff,color:#12559e,stroke:#90b8e4
    classDef planned fill:#ffffff,color:#415a6d,stroke:#bdcfdc
```

| Task | Status | Evidence | Prerequisites |
|---|---|---|---|
| W1 | done | **[Fix the mouse test](validation/profiles/mouse/PLAN.md)** · Set the strength splits, unit of analysis and perturbation before computing outcomes. | L12 |
| W2 | done | **[Recover control profiles](validation/profiles/mouse/Source.md)** · Check the archive, eye sides, normalized peaks and agreement with the earlier comparison. | W1 |
| W3 | done | **[Check the endpoint](validation/profiles/mouse/Signal.md)** · Verify intensity labels, peak definition and recording limits from the paper. | W1 |
| W4 | done | **[Solve independently](validation/profiles/mouse/cross.py)** · Cross-check both input orders and the boundary at equality without the profile solver. | W1 |
| W5 | done | **[Test the profile solver](validation/profiles/mouse/transfer.py)** · Specify the comparisons, eligible subset, paired outcomes and panels. | W1 |
| W6 | done | **[Compare measured and simulated peaks](validation/profiles/mouse/README.md)** · Report direction, detection and losses missed under each assumption. | W2 W3 W4 W5 |
| W7 | done | **[Check and publish](validation/profiles/mouse/Checks.md)** · Reproduce on a clean public copy and update the lab decision and task graph. | W6 |

The four middle tasks can share one stage. At equal task durations, W1, those four tasks, W6 and W7 take 7, 5, 5 or 4 stages on 1–4 workers. The exact lower bound is 3 + ⌈4/p⌉ for p interchangeable workers. Each required barrier is explicit. Four reach the four-stage chain. The [earlier 16-task proof](parallel/LeadSchedule.md) ends at L12. For the two successive phases the bounds add to 23, 14, 11 and 9 stages. Those are scheduling calculations with no overhead. [Measured performance](validation/profiles/parallel/README.md) refers to a separate software test.

## Previous 16 tasks

**2026-12-28 10:12 UTC** · 16 of 16 complete · 0 active · 0 planned · three external questions open.

[View the 16-task graph](Leads.svg) · [Optimal schedule](parallel/LeadSchedule.md) · [See the nested two-wave tests](validation/profiles/coupled/PLAN.md) · [Four-source decisions](validation/leads/README.md)

Four follow-up tasks (L13–L16) test heterogeneous input, dates and retinal regions, computation time and archive linkage. The [analysis plan](validation/leads/PLAN.md) distinguishes original same-eye evidence from control datasets and simulations. The [register](tasks.csv) includes earlier work. The 65-task diagram below covers a completed phase.

```mermaid
flowchart LR
    Z8[Checked release]:::done
    L01["L01 · Set external tests"]:::done
    Z8 --> L01
    L02["L02 · Shayan"]:::done
    Z8 --> L02
    L03["L03 · Zhang"]:::done
    Z8 --> L03
    L04["L04 · Crabtree"]:::done
    Z8 --> L04
    L05["L05 · Harvard"]:::done
    Z8 --> L05
    L06["L06 · Response model"]:::done
    L01 --> L06
    L07["L07 · Test held-out peaks"]:::done
    L06 --> L07
    L08["L08 · Simulate joint observations"]:::done
    L06 --> L08
    L09["L09 · Review tool"]:::done
    L06 --> L09
    L10["L10 · Check calculations independently"]:::done
    L06 --> L10
    L13["L13 · Check heterogeneous responses"]:::done
    L06 --> L13
    L14["L14 · Check an independent primate series"]:::done
    Z8 --> L14
    L15["L15 · Time the profile workload"]:::done
    L10 --> L15
    L16["L16 · Link existing records locally"]:::done
    L06 --> L16
    L11["L11 · Reconcile validation gaps"]:::done
    L02 --> L11
    L03 --> L11
    L04 --> L11
    L05 --> L11
    L13 --> L11
    L14 --> L11
    L12["L12 · Verify and publish"]:::done
    L07 --> L12
    L08 --> L12
    L09 --> L12
    L10 --> L12
    L11 --> L12
    L15 --> L12
    L16 --> L12
    classDef done fill:#e3f4ef,color:#0c5049,stroke:#8fc7bb
    classDef active fill:#e4f0ff,color:#12559e,stroke:#90b8e4
    classDef planned fill:#ffffff,color:#415a6d,stroke:#bdcfdc
```

| Task | Status | Decision or test | Needs | Role |
|---|---|---|---|---|
| L01 | done | **[Set external tests](validation/leads/PLAN.md)** · Fix inclusion rules and prediction comparison before calculating new control results. | Z8 | Lead |
| L02 | done | **[Shayan](validation/leads/shayan/README.md)** · Check eye correspondence, repeat visits, chart uncertainty and any accessible source table. | Z8 | Animal |
| L03 | done | **[Zhang](validation/leads/zhang/README.md)** · Resolve what can be verified across publications, repositories and related cohorts. | Z8 | Evidence |
| L04 | done | **[Crabtree](validation/leads/crab/README.md)** · Check analysis side, accessible files and reader requirements. | Z8 | Rodent |
| L05 | done | **[Harvard](validation/leads/harvard/README.md)** · Compare metadata with published figures. Preserve uncertain dates and units. | Z8 | Lead |
| L06 | done | **[Response model](validation/profiles/Method.md)** · Distinguish effective light from vertical response on an ordered curve with bounded error. | L01 | Lead |
| L07 | done | **[Test held-out peaks](validation/profiles/Control.md)** · Predict the middle strength and test linkage and measurement assumptions. | L06 | Lead |
| L08 | done | **[Simulate joint observations](validation/profiles/Simulation.md)** · Test clearing, shared reader error and technical exclusions with known truth. | L06 | Lead |
| L09 | done | **[Review tool](Profile.html)** · Offer an offline example and local sensitivity check with explicit stop conditions. | L06 | Lead + audit |
| L10 | done | **[Check calculations independently](validation/profiles/Checks.md)** · Compare with an independent solution and check edge cases and examples. | L06 | Rodent |
| L13 | done | **[Check heterogeneous responses](validation/leads/harvard/Heterogeneity.md)** · Prove which combinations of input changes can reproduce the published means and SDs. | L06 | Rodent |
| L14 | done | **[Check an independent primate series](validation/leads/primate/README.md)** · Verify printed eye labels and examine sensitivity to date and retinal region. | Z8 | Animal |
| L15 | done | **[Time the profile workload](validation/profiles/parallel/README.md)** · Compare one, two and four workers with the prespecified Amdahl prediction. | L10 | Audit |
| L16 | done | **[Link existing records locally](validation/profiles/archive/README.md)** · Test recording keys and coverage in a local batch using fictional records. | L06 | Audit |
| L11 | done | **[Reconcile validation gaps](validation/leads/README.md)** · Assess source overlap, separate direct from partial evidence and rank the next existing record. | L02 L03 L04 L05 L13 L14 | Evidence + lead |
| L12 | done | **[Verify and publish](validation/leads/Verification.md)** · Reproduce from a public copy and publish a concise Bristol handoff and research summary. | L07 L08 L09 L10 L11 L15 L16 | Lead |

[Source assessment](validation/Evidence.md) · [Updates](UPDATES.md) · [Independent questions](parallel/Readiness.md) · [New Amdahl test](validation/profiles/parallel/README.md)

## Prior release · 65 tasks

The following schedule and timing trials are preserved for the prior release. The new tasks above are excluded from that benchmark.

![Release checks and independent evidence requirements](Current.svg)

[Verified release](validation/Verification.md) · [Current decisions](parallel/Status.md) · [Amdahl test](parallel/release/Results.md) · [Original downloads](parallel/release/Receipt.md) · [Dependency register](tasks.csv) · [Four-agent schedule](parallel/Graph.md) · [Updates](UPDATES.md)

[All 65 tasks](parallel/Combined.md) · [Cost of handoffs](parallel/Cost.md) · [Which records matter](parallel/Readiness.md) · [Kit check](parallel/kit_check.py)

## Post-release checks

These eight checks extend the 57-task research phase. Four independent checks follow the original release. An arrow is a prerequisite. The three external questions can be investigated independently once their own source records are available.

```mermaid
flowchart LR
    Y11["Verified release"]:::done
    Z1["Z1 · Verify public downloads"]:::done
    Y11 --> Z1
    Z2["Z2 · Specialist capacity"]:::done
    Y11 --> Z2
    Z3["Z3 · Freeze two predictions"]:::done
    Y11 --> Z3
    Z4["Z4 · Check independent gates"]:::done
    Y11 --> Z4
    Z5["Z5 · Time the released verifier"]:::done
    Z1 --> Z5
    Z3 --> Z5
    Z6["Z6 · Audit forecast errors"]:::done
    Z5 --> Z6
    Z7["Z7 · Correct the compact form"]:::done
    Z4 --> Z7
    Z8["Z8 · Publish verified status"]:::done
    Z2 --> Z8
    Z6 --> Z8
    Z7 --> Z8
    classDef done fill:#e3f4ef,color:#0c5049,stroke:#8fc7bb
    classDef active fill:#e4f0ff,color:#12559e,stroke:#90b8e4
    classDef planned fill:#ffffff,color:#415a6d,stroke:#bdcfdc
```

| Task | Status | Check | Requires | Owner |
|---|---|---|---|---|
| Z1 | done | **[Verify public downloads](parallel/release/Receipt.md)** · Check all five anonymous assets and both manifests | Y11 | Lead |
| Z2 | done | **[Specialist capacity](parallel/owners/README.md)** · Prove the minimum number of transfers required to shorten the fixed-role schedule | Y11 | Rodent |
| Z3 | done | **[Freeze two predictions](parallel/release/Plan.md)** · Derive the two scaling predictions using only earlier trials | Y11 | Evidence |
| Z4 | done | **[Check independent gates](parallel/Readiness.md)** · Identify which existing records can answer each question independently | Y11 | Animal |
| Z5 | done | **[Time the released verifier](parallel/release/times.json)** · Run all 166 shipped commands in balanced blocks at one through four workers | Z1 Z3 | Lead |
| Z6 | done | **[Audit forecast errors](parallel/release/Results.md)** · Check output equality, forecast errors and sensitivity to excluding a block | Z5 | Evidence |
| Z7 | done | **[Correct the compact form](Review-plan.md)** · Match the two-visit controls, distinguish missing endpoints and retest the handout | Z4 | Animal |
| Z8 | done | **[Publish verified status](parallel/Status.md)** · Reconcile the board, verify the updated kit and publish the evidence and timing decisions | Z2 Z6 Z7 | Lead |

## Frozen 57-task phase

These task and timing counts refer to the earlier phase. The 40 older completed entries are distinct. All phases track the same three open research questions.

![Four-agent plan, one critical chain and three open evidence questions.](Task-Graph.svg)

[Decision rules](validation/PLAN.md) · [Dependency register](tasks.csv) · [Updates](UPDATES.md) · [Project](README.md)

The diagram shows one optimal four-agent schedule if all 57 tasks take one equal step. The left column marks a longest dependency chain. Rows give feasible simultaneous work. The register gives the complete prerequisites. See the [proof and limits](parallel/Graph.md). This is a scenario, separate from measured computer time. The lead supervised [two Python timing runs](parallel/Work.md), [fixed-work timing](parallel/kernels/README.md) and a [browser order trial](parallel/kernels/Dispatch.md). The performance audit could finish independently of the evidence review. The task count includes calculations, source checks and delivery. Evidence status changes only when the observations support a test.

<details>
<summary>Show the dependency graph for all new tasks</summary>

An arrow leads from a prerequisite to the task it enables. Repeated paths and earlier tasks are omitted. Every prerequisite appears in the register below. Green marks completed work, blue marks active work and white marks planned work. External evidence is tracked separately.

```mermaid
flowchart TB
    Y01["Y01 · Freeze decision rules"]:::done
    Y02["Y02 · Rodent sources"]:::done
    Y03["Y03 · Other species"]:::done
    Y04["Y04 · Human comparisons"]:::done
    Y05["Y05 · Bristol and visibility"]:::done
    Y06["Y06 · Time the fixed queue"]:::done
    Y01 --> Y06
    Y07["Y07 · Independent control"]:::done
    Y01 --> Y07
    Y12["Y12 · Independent graders"]:::done
    Y02 --> Y12
    Y13["Y13 · Repeated human recordings"]:::done
    Y04 --> Y13
    Y14["Y14 · Independent control replay"]:::done
    Y03 --> Y14
    Y01 --> Y14
    Y15["Y15 · Repeated rat outcomes"]:::done
    Y13 --> Y15
    Y16["Y16 · Held-out side comparison"]:::done
    Y01 --> Y16
    Y17["Y17 · Publication overlap"]:::done
    Y14 --> Y17
    Y18["Y18 · Time and family checks"]:::done
    Y12 --> Y18
    Y16 --> Y18
    Y19["Y19 · Thesis source records"]:::done
    Y18 --> Y19
    Y20["Y20 · Independent facility"]:::done
    Y17 --> Y20
    Y21["Y21 · Independent reading"]:::done
    Y15 --> Y21
    Y03 --> Y21
    Y12 --> Y21
    Y22["Y22 · Six-mouse scenarios"]:::done
    Y16 --> Y22
    Y23["Y23 · Independent thesis reading"]:::done
    Y21 --> Y23
    Y24["Y24 · Separate clinical score components"]:::done
    Y22 --> Y24
    Y30["Y30 · Missing cell grades"]:::done
    Y20 --> Y30
    Y25["Y25 · Independent score solution"]:::done
    Y19 --> Y25
    Y26["Y26 · Design across facilities"]:::done
    Y20 --> Y26
    Y22 --> Y26
    Y27["Y27 · Repeat amplitude search"]:::done
    Y23 --> Y27
    Y28["Y28 · Score and visibility"]:::done
    Y24 --> Y28
    Y31["Y31 · Match sampling schemes"]:::done
    Y26 --> Y31
    Y32["Y32 · Check human timing and overlap"]:::done
    Y25 --> Y32
    Y33["Y33 · Structure and ERG keys"]:::done
    Y32 --> Y33
    Y34["Y34 · Lesion masks on unchanged images"]:::done
    Y31 --> Y34
    Y35["Y35 · Separate replay and paired grades"]:::done
    Y27 --> Y35
    Y36["Y36 · Rabbit repeatability"]:::done
    Y28 --> Y36
    Y37["Y37 · Opposite eye movements"]:::done
    Y32 --> Y37
    Y38["Y38 · Repeatability audit"]:::done
    Y35 --> Y38
    Y39["Y39 · Bristol comparison"]:::done
    Y34 --> Y39
    Y05 --> Y39
    Y40["Y40 · Ties and visit budgets"]:::done
    Y38 --> Y40
    Y24 --> Y40
    Y41["Y41 · Two-stage retrieval"]:::done
    Y33 --> Y41
    Y24 --> Y41
    Y42["Y42 · Selection rules"]:::done
    Y36 --> Y42
    Y43["Y43 · Budget by eye events"]:::done
    Y40 --> Y43
    Y42 --> Y43
    Y44["Y44 · Under-reading stress"]:::done
    Y41 --> Y44
    Y45["Y45 · Independent calculator checks"]:::done
    Y39 --> Y45
    Y29["Y29 · Offline decision aid"]:::done
    Y43 --> Y29
    Y45 --> Y29
    Y08["Y08 · Cross-check linkage"]:::done
    Y07 --> Y08
    Y30 --> Y08
    Y37 --> Y08
    Y39 --> Y08
    Y40 --> Y08
    Y41 --> Y08
    Y42 --> Y08
    Y09["Y09 · Decide lab value"]:::done
    Y08 --> Y09
    Y43 --> Y09
    Y44 --> Y09
    Y10["Y10 · Audit parallel work"]:::done
    Y06 --> Y10
    Y46["Y46 · Retrieval costs"]:::done
    Y43 --> Y46
    Y44 --> Y46
    Y47["Y47 · Independent page replay"]:::done
    Y29 --> Y47
    Y44 --> Y47
    Y48["Y48 · Reopen uncertain records"]:::done
    Y08 --> Y48
    Y49["Y49 · Time the full queue"]:::done
    Y10 --> Y49
    Y47 --> Y49
    Y50["Y50 · Test one report"]:::done
    Y08 --> Y50
    Y29 --> Y50
    Y51["Y51 · Independent report replay"]:::done
    Y50 --> Y51
    Y52["Y52 · Speed up exact bounds"]:::done
    Y49 --> Y52
    Y53["Y53 · Speed up path search"]:::done
    Y49 --> Y53
    Y54["Y54 · Retime identical work"]:::done
    Y52 --> Y54
    Y53 --> Y54
    Y55["Y55 · Bristol cohort check"]:::done
    Y51 --> Y55
    Y56["Y56 · Direction of visibility"]:::done
    Y51 --> Y56
    Y57["Y57 · ERG recordability"]:::done
    Y51 --> Y57
    Y11["Y11 · Verify and release"]:::done
    Y09 --> Y11
    Y46 --> Y11
    Y48 --> Y11
    Y54 --> Y11
    Y55 --> Y11
    Y56 --> Y11
    Y57 --> Y11
    classDef done fill:#e3f4ef,color:#0c5049,stroke:#8fc7bb
    classDef active fill:#e4f0ff,color:#12559e,stroke:#90b8e4
    classDef planned fill:#ffffff,color:#415a6d,stroke:#bdcfdc
```

</details>

## Independent validation

| ID | Status | Evidence or exit condition | Requires | Owner |
|---|---|---|---|---|
| Y01 | done | **[Freeze decision rules](validation/PLAN.md)** · Define the three tests, independence and the held-out timing target | H4 | Lead |
| Y02 | done | **[Rodent sources](rodent/README.md)** · Check independent eye identifiers and repeated ocular observations | F1a M3 | Rodent |
| Y03 | done | **[Other species](animal/README.md)** · Check retinal findings, opacity, visit timing and absolute ERG | F3 F4 | Animal |
| Y04 | done | **[Human comparisons](human-link/README.md)** · Test an eye-level implication in a separate population without exporting participant records | F5 F8 | Evidence |
| Y05 | done | **[Bristol and visibility](validation/Bristol.md)** · Check accessible primary labels, repeated fields and the effect of losing a view | T3 T4 | Lead |
| Y06 | done | **[Time the fixed queue](parallel/README.md)** · Measure all 69 checks at 1, 2 and 4 workers and audit the forecast and load balance | Y01 H2 | Lead |
| Y07 | done | **[Independent control](control/README.md)** · Test one measurement assumption against externally linked observations | Y01 | Lead |
| Y12 | done | **[Independent graders](fields-link/README.md)** · Check whether reported agreement includes invisible or ungradable regions | Y02 | Rodent |
| Y13 | done | **[Repeated human recordings](human-link/Serial.md)** · Verify paired amplitude changes under uncertain side order and optical exclusions | Y04 | Evidence |
| Y14 | done | **[Independent control replay](control/sql/README.md)** · Recount the locked sample and evaluate directional bias from the same public records | Y03 Y01 | Animal |
| Y15 | done | **[Repeated rat outcomes](rat-link/README.md)** · Test the identity, schedule and attrition assumptions in recurrent uveitis records | Y13 | Evidence |
| Y16 | done | **[Held-out side comparison](control/Holdout.md)** · Check a suspected direction effect in animals outside the paired analysis | Y01 | Lead |
| Y17 | done | **[Publication overlap](order-check/README.md)** · Check eye orientation, duplicate sources and date alignment against the original JAX spreadsheets | Y14 | Animal |
| Y18 | done | **[Time and family checks](side-check/README.md)** · Test date, litter and missingness dependence independently | Y12 Y16 | Rodent |
| Y19 | done | **[Thesis source records](theses/README.md)** · Check whether a second publication or thesis gives new eye keys | Y18 | Rodent |
| Y20 | done | **[Independent facility](outside/README.md)** · Challenge the inter-eye asymmetry at another site without assuming transfer between cohorts | Y17 | Animal |
| Y21 | done | **[Independent reading](validation/Checks.md)** · Test case mapping, reader denominators and changes over calendar time | Y15 Y03 Y12 | Evidence |
| Y22 | done | **[Six-mouse scenarios](control/Design.md)** · Measure how side assignment affects the same decision using exact sampling without replacement | Y16 | Lead |
| Y23 | done | **[Independent thesis reading](validation/Vector.md)** · Check the source of ambiguous grade readings without relying on the first extraction | Y21 | Evidence |
| Y24 | done | **[Separate clinical score components](components/README.md)** · Quantify whether one score could obscure a change in a distinct component | Y22 | Lead |
| Y30 | done | **[Missing cell grades](partial-link/README.md)** · Check an example where absent flare and cell grading diverge | Y20 | Animal |
| Y25 | done | **[Independent score solution](components/independent/README.md)** · Verify the exact same-eye limits with a second algorithm and bounded toy histories | Y19 | Rodent |
| Y26 | done | **[Design across facilities](outside-transfer/README.md)** · Test the side assignment rule in an independent monitoring program and report sensitivity | Y20 Y22 | Animal |
| Y27 | done | **[Repeat amplitude search](serial/README.md)** · Check additional longitudinal series for repeat quality-controlled absolute values and eye linkage | Y23 | Evidence |
| Y28 | done | **[Score and visibility](components/Visibility.md)** · Test earlier grade errors, caption exclusions and stability of whole-score decisions | Y24 | Lead |
| Y31 | done | **[Match sampling schemes](outside-transfer/matched/README.md)** · Test the two archives using the same selection rule and stress the effect of missing outcomes | Y26 | Animal |
| Y32 | done | **[Check human timing and overlap](validation/Overlap.md)** · Independently verify timing and population overlap for the newly located human series | Y25 | Rodent |
| Y33 | done | **[Structure and ERG keys](function-check/README.md)** · Check whether public structure and function spreadsheets actually share animal and side identifiers | Y32 | Rodent |
| Y34 | done | **[Lesion masks on unchanged images](exposure/README.md)** · Check repeat reader markings on identical fields, independently of new lesions | Y31 | Animal |
| Y35 | done | **[Separate replay and paired grades](components/vcheck/README.md)** · Recompute possible visibility effects without the first algorithm and test opposing eye changes | Y27 | Evidence |
| Y36 | done | **[Rabbit repeatability](repeat/README.md)** · Test agreement of longitudinal and fellow-eye classifications on actual repeated ERGs | Y28 | Lead |
| Y37 | done | **[Opposite eye movements](flip/README.md)** · Check whether a steady bilateral sum conceals opposing eye movements in experimental uveitis | Y32 | Rodent |
| Y38 | done | **[Repeatability audit](repeat/Audit.md)** · Check rabbit time, strength, amplitude unit, quality evidence and joins independently | Y35 | Evidence |
| Y39 | done | **[Bristol comparison](bridge/Bristol.md)** · Identify a decision that survives grading convention and denominator checks | Y34 Y05 | Animal |
| Y40 | done | **[Ties and visit budgets](bridge/budget/README.md)** · Compute exact interval coverage with and without representation of every mouse | Y38 Y24 | Evidence |
| Y41 | done | **[Two-stage retrieval](bridge/adaptive/README.md)** · Verify the smallest attainable first-pass workload and maximum follow-up burden | Y33 Y24 | Rodent |
| Y42 | done | **[Selection rules](bridge/README.md)** · Bound the missed same-eye changes and the cost of interval selection | Y36 Y24 | Lead |
| Y43 | done | **[Budget by eye events](bridge/Cost.md)** · Optimize the worst-case number of missed eye events separately from the number of missed intervals | Y40 Y42 | Lead |
| Y44 | done | **[Under-reading stress](bridge/adaptive/Stress.md)** · Recheck the review burden when a single structural category might be missed | Y41 | Rodent |
| Y45 | done | **[Independent calculator checks](decision/README.md)** · Compare grade allocations and amplitude decisions against an independent exhaustive calculation | Y39 | Animal |
| Y29 | done | **[Offline decision aid](Validation.html)** · Explore score and side assumptions with no server or uploads and verify offline use | Y24 Y26 Y28 Y36 Y43 Y45 | Lead |
| Y08 | done | **[Cross-check linkage](validation/evidence.csv)** · Verify best candidates, population independence, endpoint keys and exclusions | Y02 Y03 Y04 Y05 Y07 Y12 Y13 Y14 Y15 Y16 Y17 Y18 Y19 Y20 Y21 Y22 Y23 Y24 Y25 Y26 Y27 Y28 Y30 Y31 Y32 Y33 Y34 Y35 Y36 Y37 Y38 Y39 Y40 Y41 Y42 | Evidence |
| Y09 | done | **[Decide lab value](validation/README.md)** · State which external questions changed and specify the next test capable of changing a lab conclusion | Y08 Y43 Y44 | Lead |
| Y10 | done | **[Audit parallel work](parallel/Work.md)** · Separate observed agent overlap from numerical speedup and identify serial dependencies | Y06 | Lead |
| Y46 | done | **[Retrieval costs](bridge/value/README.md)** · Compare exact cost bounds and identify when screening is more expensive than reading everything | Y41 Y43 Y44 | Rodent |
| Y47 | done | **[Independent page replay](decision/test-conditional.cjs)** · Verify all conditional menu states and transitions against an independent oracle | Y29 Y41 Y44 | Animal |
| Y48 | done | **[Reopen uncertain records](validation/Rechecks.md)** · Recheck at-risk leads and constrain the overlap of rat inflammation and terminal tissue scores | Y08 | Evidence |
| Y49 | done | **[Time the full queue](parallel/schedule/Results.md)** · Compare four worker counts and test a rearranged browser queue on the identical release snapshot | Y10 Y29 Y47 | Lead |
| Y50 | done | **[Test one report](window/README.md)** · Reconcile the original roster, comparable fields, reader agreement and qualified same-eye function with the report | Y08 Y39 Y29 | Lead |
| Y51 | done | **[Independent report replay](window/Independent.md)** · Challenge the local report with missing, mismatched and contradictory rows without exposing any eye record | Y50 | Evidence |
| Y52 | done | **[Speed up exact bounds](parallel/kernels/Exact.md)** · Match every score and history, including cap, overflow and tie checks | Y49 | Rodent |
| Y53 | done | **[Speed up path search](parallel/kernels/Paths.md)** · Verify feasibility, minimum cost and witness selection with independent tests | Y49 | Evidence |
| Y54 | done | **[Retime identical work](parallel/kernels/README.md)** · Run matched four-worker comparisons and a new Amdahl forecast on unchanged commands | Y52 Y53 | Lead |
| Y55 | done | **[Bristol cohort check](validation/ward/README.md)** · Test which within-eye conclusions survive changing membership and identical structural grade distributions | Y51 | Evidence |
| Y56 | done | **[Direction of visibility](window/Visibility.md)** · Separate improving and worsening fields and require original structural pairs in every numeric comparison | Y51 | Rodent |
| Y57 | done | **[ERG recordability](validation/animal/recordability.md)** · Keep absent and non-recordable outcomes apart from numeric zero and technical rejection in the local report | Y51 | Animal |
| Y11 | done | **[Verify and release](validation/Verification.md)** · Check calculations, public package, summaries and task dependencies | Y09 Y10 Y29 Y46 Y47 Y48 Y49 Y51 Y54 Y55 Y56 Y57 | Lead |

## External evidence still needed

| ID | Status | Evidence or exit condition | Requires | Owner |
|---|---|---|---|---|
| Q1 | external | **[Verified same-eye export](archive/README.md)** · Independent animal, eye, visit and endpoint keys with separate expert assessments of inflammation and structural damage at both visits | F1 T1 | External |
| Q2 | external | **[Visibility evidence](fields/README.md)** · Independent masked visibility grades and comparable field coverage in the same eyes at each visit | T3 | External |
| Q3 | external | **[Functional endpoint](mouse/README.md)** · Quality-qualified repeat absolute ERGs linked to those same eyes with matched measures, settings, reference and units over time | F2 M3 | External |

## Earlier work

| ID | Status | Evidence or exit condition | Requires | Owner |
|---|---|---|---|---|
| T1 | done | **[Archive contract](archive/README.md)** · Reject invalid grades and report schedule, attrition and ERG quality | — | Methods |
| V1 | done | **[Bilateral source](source/README.md)** · Record uncertain readings and grading limits for six mice | — | Lead |
| V2 | done | **[Possible eye histories](model/README.md)** · Establish the forced example and exact cost by visibility threshold | V1 | Lead |
| V3 | done | **[Independent enumeration](proof/README.md)** · Check the full grid with separate state enumeration | V1 | Methods |
| V4 | done | **[Fixed miss counts](model/Simulation.md)** · Compare random placement, directed placement and correlated errors | V2 V3 | Lead |
| V5 | done | **[Structural persistence](sensitivity/README.md)** · Condition complete paths on no latent decline and report support | V4 | Methods |
| V6 | done | **[Linked grade uncertainty](intervals/README.md)** · Compute exact bounds for an archive when only partial views may hide one category | V4 T1 | Lead |
| F1 | done | **[Direct data search](ledger/SEARCH.md)** · Separate indexed papers, retrievable files and verified eye keys | — | Evidence |
| F1a | done | **[File-level evidence](ledger/Harvard.md)** · Determine which registered files identify ERG or eye grades in the Harvard candidate | F1 | Lead |
| F2 | done | **[Rat endpoints](ledger/README.md)** · Check inflammation, photoreceptor loss and ERG at animal level | F1 | Evidence |
| F3 | done | **[Labelled primate eyes](adjacent/README.md)** · Compare localized findings, thickness and ratio versus amplitude | F1 | Anatomy |
| F4 | done | **[Veterinary comparisons](vet/README.md)** · Audit paired b-wave responses and missing anatomy in seven horses | F1 | Anatomy |
| F5 | done | **[Human evidence](human/README.md)** · Bound recorded anterior relapses and fibrosis in the later abnormal ERG stratum | F1 | Methods |
| F6 | done | **[Optical effect on ERG](optics/README.md)** · Quantify optical changes compatible with amplitude ratios and challenge a simple model | F4 | Methods |
| M1 | done | **[Matched mouse series](mouse/README.md)** · Retain conflicting mean and plotted positive grades as separate readings | F1 | Evidence |
| M2 | done | **[Fellow-eye pairings](errors/README.md)** · Check error bars over possible bilateral pairings | M1 | Methods |
| M3 | done | **[Thickness and ERG](thickness/README.md)** · Bound overlap without matching markers or crediting hidden dots | M1 | Lead |
| M4 | done | **[Calibration challenge](critique/README.md)** · Cross-check thickness and reproduce 360 settings with a counterexample | M2 M3 | Anatomy |
| M5 | done | **[Masked grade report](zhu/README.md)** · Verify whether changes remain informative at wider chart tolerances | M1 | Evidence |
| M6 | done | **[Two structural readouts](joint/README.md)** · Test if one visibility explanation works for both structural series | V1 V2 | Anatomy |
| T2 | done | **[Browser parity](webcheck/README.md)** · Compare browser and Python aggregate counts and error handling | T1 | Methods |
| T3 | done | **[Visibility coding](clarity/README.md)** · Keep a lost view distinct from the worst score and model field coverage | T1 | Methods |
| T4 | done | **[Bristol archive fit](external/README.md)** · Check original eye identifiers in candidate records and decision value | F1 T1 | Evidence |
| T5 | done | **[Next scheduled visit](persistence/README.md)** · Check persistence without skipping unavailable follow-up | T1 | Evidence |
| V7 | done | **[Vitreous grade sensitivity](read/README.md)** · Test how local grading errors affect the two illustrative mice | V2 M6 | Anatomy |
| F7 | done | **[Decision and prior work](value/README.md)** · Challenge novelty and define a decision worth changing | F1 T4 | Evidence |
| T6 | done | **[Laterality check](side/README.md)** · Test whether within-mouse orientation predicts later histology beyond tied outcomes | T1 | Evidence |
| T7 | done | **[Fixed review budget](reread/README.md)** · Compare dates under a fixed review budget with all feasible ties | T6 | Evidence |
| T8 | done | **[Lost structural views](missing/README.md)** · Account for all measured vitreous falls even when the structural image is ungradable | T1 | Methods |
| M7 | done | **[Shared score components](anchors/README.md)** · Identify whether the same features enter two nominally separate measurements | F1 | Anatomy |
| T9 | done | **[Unknown V and S](denominator/README.md)** · Bound the rate of joint change when the number of eligible windows itself is unknown | T1 | Evidence |
| F8 | done | **[Local versus global function](linked/README.md)** · Verify explicitly linked formal fields and full-field electrical follow-up in human reports | F5 | Evidence |
| F9 | done | **[Spatial response model](spatial/README.md)** · Quantify when an unchanged global measurement can hide a local change | F6 F8 | Lead |
| H1 | done | **[Offline workbench](Explore.html)** · Exercise assumptions and a fictional archive offline on desktop and mobile | M4 V4 V6 F6 T2 T5 | Lead |
| H5 | done | **[Expanded lab controls](app/README.md)** · Cross-check visit and visibility comparisons, missing views and spatial response controls | H1 T8 F9 | Lead |
| H2 | done | **[Reproduction and scaling](replay/README.md)** · Time identical work on one, two and four workers and test a held-out Amdahl prediction | V5 F5 M5 T2 | Lead |
| H3 | done | **[Lab decision brief](Brief.pdf)** · Provide a one-meeting archive proposal, alternatives and stopping criteria | V6 V7 F6 F7 M6 M7 T3 T4 T5 T6 T7 T8 T9 F8 F9 H1 H5 | Lead |
| V8 | done | **[Eye correspondence](pairing/README.md)** · Test whether a single unknown left-right match changes the direction of the comparison | V2 V3 T6 H5 | Lead |
| H6 | done | **[Interactive eye match](app/README.md)** · Recalculate the matched example offline and cross-check all 84 comparison settings | V8 H5 | Lead |
| H4 | done | **[Release checks](VERIFICATION.md)** · Check the extracted package, references and public repository | H2 H3 H6 F1a | Lead |
