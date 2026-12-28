# One consistent side assignment can reverse every direction

**All six clinical scores could rise in the structurally positive right eyes. All six could instead fall.** These two mathematical examples preserve the very same per-rat bilateral clinical averages at both dates, the same terminal structural scores on the right, and the plotted mean and standard error. The only change is which clinical track is called right for the entire archive, at both visits.

## A witness, not observed animals

The rows below are invented feasible allocations of [Crabtree et al., Figures 1 and 3](https://doi.org/10.1371/journal.pone.0270972). Assume complete rat overlap, day-14 right-eye histology and the printed score grid as in the [terminal check](../../README.md). The paper's statistics paragraph conflicts with its right-eye description. If histology was averaged between eyes, withdraw the right-eye conclusion.

| Figure 3 shape | Clinical track A, day 12 → 14 | Clinical track B, day 12 → 14 |
|---|---|---|
| Circle | 0 → 0.5 | 1 → 0 |
| Circle | 0.5 → 3 | 1 → 0 |
| Circle | 0 → 1 | 2 → 0.5 |
| Circle | 1 → 3 | 4 → 0 |
| Square | 0 → 0.5 | 0.5 → 0 |
| Triangle | 0 → 1 | 1 → 0 |

The [independent checker](witness.py) supplies the other eight rats and verifies all six clinical bars and upper caps within two pixels. Assign track A to the right throughout, or assign track B to the right throughout. Allowing a different fixed orientation per rat permits every count from zero through six falls. These possibilities persist if the error bars are discarded. No assertion is made that a side label actually changed.

**What the means alone force.** All four circle observations have positive structural scores. The four rat means total 19 then 16 quarter units. At least one rat average fell, so at least one eye in that stratum fell. Four rat averages cannot have fallen, since each fall costs at least one quarter unit. None of this selects a side.

This tests a [two-date arithmetic question](../README.md) only. It cannot enter the [paired review protocol](../../../../window/Protocol.md). Day 13 intervenes, the clinical measure concerns the anterior eye, and structural histology exists only at the terminal time. A consistent database join cannot establish anatomical laterality without source checks.

Run `python -B validation/crab/change/audit/witness.py`. Numerical constraints adapted from © 2022 Crabtree et al., [PLOS ONE 17, e0270972](https://doi.org/10.1371/journal.pone.0270972), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
