# Does one gain explain both rabbit waves?

**Only four of ten eyes passed the ordering check. Three of those four required different gains for the two waves.** Even this small group represents just two rabbits. The fourth eye admitted a shared gain either below or above one. The outcome changes with linkage, block and error tolerance. It warrants a check of the recording assumptions before interpreting a failed model.

## Primary comparison

The [dated plan](PLAN.md) uses the study key and recording blocks 1 and 2. For each eye, compare the same five strengths (0.1, 0.3, 1, 3 and 10 cd·s/m²), with at most 10% relative error per peak. Let each wave have its own positive nondecreasing response curve held fixed across blocks. Both curves see a common horizontal input factor q in [0.5, 2]. Ask whether the two later waves can also share a positive vertical multiplier g. Allow parameters to vary across eyes.

| Successive requirements | Eyes retained | Distinct animals retained |
|---|---:|---:|
| Both profiles positive at both visits | 10 | 5 |
| Pass the internal order test | 4 | 2 |
| Each wave can fit individually | 4 | 2 |
| A shared q works with separate gains | 4 | 2 |
| One common gain also works | 1 | 1 |
| The common gain can equal 1 | 0 | 0 |

All six initial failures were in the b-wave. There is no basis to interpret those six as evidence against a common recording gain specifically. Of the four remaining eyes, three from two animals rule out that explanation within this model. The [single-wave test](../Control.md) allowed g = 1 for three of ten b-waves. None remained compatible with g = 1 when both waves had to fit.

**Two examples from the [exact limits](branches.csv).** Because neighboring strengths differ by at least a factor of three, only q = 1 changes the ordering inside the allowed range. Each interval below is rounded for display.

* Rank 5, right eye. Both waves can fit at the same q only for q > 1. Then the a-wave requires a gain of 1.090–1.530 and the b-wave 0.787–0.897. Their allowed gains cannot overlap. This rank is outside the two disputed links.
* Rank 4, right eye. A shared gain can lie in **[0.958, 0.986] or [1.035, 1.307]**. Collapsing these intervals into one would wrongly include 1. This rank has a linkage conflict. Neither direction is established.

## How stable is that decision?

Each row partitions eyes by the first failed condition or the final fit. The table shows eyes followed by distinct animals in parentheses for nonzero cells. Animals can contribute two eyes and span categories. Never add the animal counts across columns. All rows reuse the same source.

| Setting | Order fails | Individual fit fails | No shared q | No shared g | Common g excludes 1 | g = 1 possible |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 6 (3) | 0 | 0 | 3 (2) | 1 (1) | 0 |
| Error 5% | 7 (4) | 0 | 2 (1) | 0 | 1 (1) | 0 |
| Error 20% | 2 (1) | 3 (2) | 0 | 1 (1) | 1 (1) | 3 (2) |
| Omit 10 cd·s/m² | 6 (3) | 0 | 0 | 2 (2) | 2 (2) | 0 |
| Name numeral | 6 (3) | 0 | 0 | 2 (1) | 1 (1) | 1 (1) |
| Omit disputed ranks 3 and 4 | 4 (2) | 0 | 0 | 2 (1) | 0 | 0 |
| Blocks 2 and 3 | 6 (3) | 0 | 0 | 0 | 2 (1) | 2 (1) |

Each alternative changes just one primary condition here. See [all 36 combinations](rabbit.csv). More generous error admits eyes to later checks, so individual failure categories need not shrink. Removing disputed links leaves just one animal with two order-compatible eyes. In the later block comparison a shared gain works in all four order-compatible eyes. The [source audit](../../../repeat/Audit.md) documents conflicting identifiers and a 31–32 day separation in the first pair versus ten days in the second. The later pair's context is unresolved. These are sensitivity checks without independent replication.

## Within-block check at a known nominal input ratio

Match strengths 0.01, 0.1, 1 with 0.03, 0.3, 3 within the same block and eye. Use q = 3 and 10% error. These readings are disjoint. The tripled nominal strength does not establish the effective retinal input. The [earlier comparison](../direction/README.md) discusses the reported b-wave dip.

| Block | Excluded | Order fails | No shared g | Common g excludes 1 | g = 1 possible |
|---|---:|---:|---:|---:|---:|
| 1 | 1 (1) | 8 (5) | 0 | 0 | 1 (1) |
| 2 | 0 | 10 (5) | 0 | 0 | 0 |
| 3 | 0 | 9 (5) | 0 | 1 (1) | 0 |
| 1, two strongest pairs | 0 | 0 | 2 (1) | 2 (1) | 6 (3) |
| 2, two strongest pairs | 0 | 0 | 0 | 2 (1) | 8 (4) |
| 3, two strongest pairs | 0 | 0 | 0 | 5 (3) | 5 (3) |

All order-compatible eyes in this table permit separate gains at the nominal q. All common gains excluding 1 here are below 1. Even within one block, the shortened comparison can exclude g = 1 or any common gain. A failed cross-block fit alone cannot identify a recording fault, structural injury or a change in transmission. Check waveform quality, the rising segment and source keys first. This control supplies no raw traces, trace-level acceptance flags or uveitis grades.

## Source and offline checks

[Michael Bach, Figshare v1](https://doi.org/10.6084/m9.figshare.4246982.v1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), accompanies [Luebke, Anton and Bach](https://doi.org/10.1007/s10633-017-9582-1). The deposited v-log-i.R lines 9–30 plot PeakN1Ampl as a-wave and PeakP1Ampl as b-wave without sign reversal. [The extra N1 table](n1_10.csv) retains only rank, block, level 10 and the two signed peaks in hundredths of µV. It supplements the [six-level N1 extract](../direction/n1.csv) and [P1 extract](../../../repeat/pairs.csv). If any required peak is nonpositive, exclude that entire eye comparison before fitting. The only such value at the seven retained levels is −14.17 µV at 0.01 in block 1.

Run from the repository root with the Python standard library. The second command optionally verifies the [original workbook](https://ndownloader.figshare.com/files/6925979), both recording channels, all P1 keys and the two N1 projections.

~~~text
python -B -S validation/profiles/coupled/rabbit.py
python -B -S validation/profiles/coupled/rabbit.py --source allDataTestRetest.xlsx
~~~

The [replay](rabbit.py) checks each fit against the [independent pooled-order solver](../independent.py) at q = 0.5, 1 and 2 across blocks or q = 3 within a block. It intersects the two waves' gains **at each q** before combining intervals. The [branch table](branches.csv) lists the four primary order-compatible eyes. Blank limits mean no fit on that branch. The detail columns in [the comparison table](rabbit.csv) subdivide the order and changed-gain counts. They do not add observations.
