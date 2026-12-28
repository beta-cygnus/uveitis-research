# Uveitis research · Same-eye outcomes

**When the vitreous grade falls, can the same eye receive a higher structural grade?** In [one published mouse interval](source/README.md) the reported totals require exactly that, if the reconstructed grades and animal labels are correct. In one compatible assignment, one missed earlier fundus category explains the rise without any change in the underlying grade. The available evidence cannot establish new damage or a corresponding decline in electrical function.

The [question for a lab](value/README.md) is whether a report based on inflammation alone should also show structure and function. Existing work already distinguishes these outcomes. The contribution here is a way to recheck original records, test whether improved visibility could account for changes and identify what still requires individual eye data.

Independent computational project for discussion with ocular inflammation researchers, including groups in Bristol. No institutional affiliation or endorsement is implied. Exploratory preclinical research only. No clinical decisions, treatment effects or new animal work.

**[Download the lab kit · 124 KB](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28/Bristol-Same-Eye-Lab.zip)** · [Full research archive · 733 KB](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28/Bristol-Same-Eye.zip) · [Release notes and checksums](https://github.com/beta-cygnus/uveitis-research/releases/tag/v2026.12.28)

[Four-page brief](Brief.pdf) · [Start here](Start.md) · [Blank review plan](Review-plan.md) · [Empty CSV header](Columns.csv)

**[Download the offline workbench](https://github.com/beta-cygnus/uveitis-research/releases/download/v2026.12.28/Explore.html)** and open the saved HTML file. [Instructions and checks](app/README.md) cover four invented datasets and approved local animal records. No server or cloud subscription is required.

**[New offline review tool](Validation.html)** · [Save the standalone file](https://raw.githubusercontent.com/beta-cygnus/uveitis-research/main/Validation.html) and open it locally. Explore the review list, choose a fixed budget, test paired grades and compare ERG denominators. [Instructions](decision/README.md) · [Unequal retrieval costs](bridge/value/README.md)

[Research updates](UPDATES.md) · [Task graph](Task-Graph.svg) · [Dependency register](TASKS.md) · [Reproduction checks](VERIFICATION.md) · [Next evidence checks](NEXT.md)

## What to bring to a lab

[Check a single report on site](window/README.md) using a roster, original component grades, independently assessed fields and two masked readers. Count compatible same-eye recordings separately. The included example is fictional. [Bristol catalogue limits](validation/pairs/README.md) · [Selection and stopping bounds](validation/yield/README.md) · [Why an animal average can mislead](validation/crab/change/README.md)

If a lab has only bilateral component scores handy, [which original eye records must be retrieved?](bridge/README.md) In one six-mouse dataset, 58 of 72 mouse-weeks suffice to retain every possible same-eye fall in vitreous grade and rise in structural grade, assuming correct sums. [A two-stage check](bridge/adaptive/README.md) can start at 39 and may need all 58. These are coverage bounds. Uncertain visibility can invalidate exclusions. A lab with complete eye-specific grades should use them all.

[Why this could matter in Bristol](bridge/Bristol.md) · [Budget by eye event](bridge/Cost.md) · [Uncertain sums](bridge/quality/README.md) · [One missed category](bridge/adaptive/Stress.md) · [Budget by interval](bridge/budget/README.md) · [Reader changes on unchanged photos](exposure/README.md) · [Rabbit repeat measurements](repeat/README.md) · [Why matching identifiers failed](function-check/README.md) · [Calculator verification](decision/README.md) · [Expanded speed test](parallel/Work.md)

## Independent validation in progress

[59 source records](validation/Evidence.md) · [Bristol pair selection](validation/Tian.md) · [Terminal rat scores](validation/crab/README.md) · [A censored same-eye example](validation/Chen.md) · [Current graph and assignments](TASKS.md) · [Three evidence tests and timing protocol](validation/PLAN.md). The release above preserves the previous analysis. Updates here examine whether external studies can supply repeated eye identifiers, visibility assessments and comparable ERG amplitudes together.

[Mouse group estimates](rodent/README.md) · [Primate case with matched images and recordings](animal/README.md) · [Human recurrence, fibrosis and ERG](human-link/README.md) · [Serial amplitudes](human-link/Serial.md) · [69-command timing study](parallel/README.md)

**New measurement checks** · [Bristol sources](validation/Bristol.md) · [Expert grading of 100 images](fields-link/README.md) · [Rat visibility and ERG](rat-link/README.md) · [Mouse opacity flags](control/README.md) · [Reserved eye pairs](control/Holdout.md) · [Side assignment scenarios](control/Design.md) · [Independent checks](validation/Checks.md)

**Source correction and transfer** · The [thesis](theses/README.md) confirms the three [original curves](validation/Vector.md). We previously described A3c incorrectly. It is the total of **all six** clinical scores. A [comparison in 60 mice at another facility](outside/README.md) failed to reproduce the relative direction of the dark and light side differences. A [coding check](partial-link/README.md) records why a missing cell grade must remain missing.

**[Which score would trigger a review?](components/README.md)** The only forced example occurs while the overall score rises. A different interval has a flat score despite a two-point structural rise. [Two algorithms](components/independent/README.md) agree across 24 settings. The [second facility](outside-transfer/README.md) also shows why a fixed comparison side can matter even when the pattern across lighting conditions differs.

**[A one-category stress](components/Visibility.md)** can remove the only disagreement with the total or create a new one. [Opposite eye changes](flip/README.md) are visible in another experimental record. The [human table](serial/README.md) links declining vitreous grades and repeated ERG amplitudes. The [matched selection check](outside-transfer/matched/README.md) compares assumptions across two mouse recording programs.

## Where to start

| Question | Evidence and next test |
|---|---|
| Does the same eye show both grade changes? | [Auckland reconstruction](source/README.md) documents a forced example and explains why frequency is uncertain. |
| Could the eye match reverse a comparison? | [One changed match](pairing/README.md) reverses a weekly comparison while preserving every bilateral grade. The [fellow-eye analysis](pairing/Fellow.md) identifies two informative mouse-weeks. |
| Could a clearer view explain the structural rise? | [Exact visibility analysis](model/README.md) and [independent check](proof/README.md) give the minimum number of missed eye-visits for a flat score in both eyes. [Optical evidence](clarity/README.md) limits the interpretation. |
| Does that explanation also cover the OCT layer score? | [Two structural measures](joint/README.md) test the same visits across both grades. One mouse constrains the answer. |
| How much does placement matter? | [Fixed nine-miss and probability simulations](model/Simulation.md) separate carefully chosen visits from scattered misses. [Additional restrictions](sensitivity/README.md) test persistent underlying structure. |
| Can thickness near baseline coexist with a lower electrical response? | [Week-12 intersection](thickness/README.md) uses distinct marks in separate mouse plots. [Fundus readings](mouse/README.md), [independent checks](thickqa/README.md), [pairing limits](errors/README.md) and a [counterexample](critique/README.md) expose the assumptions. |
| Is retinal function preserved? | [Rat evidence](ledger/README.md), [search record](ledger/SEARCH.md) and [eye-linked animal examples](adjacent/README.md) show what the data support. [Veterinary records](vet/README.md) illustrate the cost of unknown anatomy and changing clarity. |
| Which other studies constrain the question? | [Disease cohorts](human/README.md) distinguish anterior relapse, retinal anatomy and functional classification. A [masked mouse study](zhu/README.md) shows why unknown units and chart uncertainty matter. |
| Could a clearer eye change the recorded ERG? | [Optical sensitivity](optics/README.md) shows why the response curve and recording error can matter as much as light loss. |
| Could full-field recovery hide focal loss? | [Regional response model](spatial/README.md) and [empirical caveats](evidence/README.md) show how optical gain might offset a local loss. [An exact counterexample](evidence/Identification.md) shows why multiple strengths may still leave that loss unidentified. |
| Could field coverage change a measurement? | [Scar-area model](fields/README.md) tests obscuration, denominator choices and repeated coverage without assigning an anatomical grade. |
| Can the comparison run locally? | [Offline auditor](archive/README.md) checks scheduled eye visits, grade thresholds, ERG and missingness. The [browser calculation](webcheck/README.md) has a matching interface. The example is fictional. |
| Which declines are absent from complete cases? | [Measured vitreous falls](missing/README.md) keep lost structural views. A separate [joint calculation](denominator/README.md) varies missing grades when the total number of declines is itself uncertain. |
| Does a rise move or persist? | [Linked grade bounds](intervals/README.md) reuse each visit across adjacent windows. [Follow-up](persistence/README.md) checks whether the higher grade persists to the next scheduled visit. The [Bristol and veterinary sources](external/README.md) illustrate why linkage matters. |
| Why retain the side and the original grade? | [Single-grade changes](read/README.md) test the crucial boundary. [Paired histology](side/README.md) distinguishes informative from tied mice. [Value to Bristol](value/README.md) sets a practical stopping rule. |
| Are the endpoints independent? | [A Bristol example](anchors/README.md) uses some of the same marked regions in two domains. [Same-eye human observations](linked/README.md) separate global recovery and local function. An [equal-slot comparison](reread/README.md) tests whether earlier mouse grades add value. |
| Does more parallel work help? | [Timing study](replay/README.md) checks the same 80,000 simulations at one, two and four workers. |
| What has changed? | **[New offline review tool](Validation.html)** · [Save the standalone file](https://raw.githubusercontent.com/beta-cygnus/uveitis-research/main/Validation.html) and open it locally. Explore the review list, choose a fixed budget, test paired grades and compare ERG denominators. [Instructions](decision/README.md) · [Unequal retrieval costs](bridge/value/README.md)

[Research updates](UPDATES.md) summarize completed work, caveats and current priorities. |

## Reproduce the calculations

From a local copy of this project with Python 3.11 or newer, run `python -B verify.py --python-only`. Add Node 18+ and use `python -B verify.py --jobs 4` for the browser-calculation comparisons. The optional `--browser` also requires Playwright and local Chromium. No study images or new downloads are required for these checks.

## Evidence standards

Keep the individual animal, eye, visit and experiment distinct. Never link measurements by row order, shared group or a convenient match of sample sizes. Preserve ungradable observations and actual visit gaps. A visible structural lesion, tissue damage and an altered electrical response are different endpoints.

Only public study derivatives with attribution, project code and synthetic examples belong in this repository. Keep archive rows and identifiers outside a public checkout. Do not submit individual records in issues.
