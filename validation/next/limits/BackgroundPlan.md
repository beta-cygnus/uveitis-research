# A separate question for archives with two backgrounds

30 December 2026 UTC. The [Bristol and Oxford award description](https://www.fightforsight.org.uk/news/research/2026-resvrn2603-coplandxuedick/) motivates a question about differences across disease backgrounds. It does not specify an available ERG archive, a four-cell design or a need for this software. The proposed extension concerns statistical interpretation of existing, de-identified electrical measurements only.

The [Bristol chart example](clinic/README.md) compares two group trajectories. It supplies neither a second cohort within each background nor the interaction below. It must never be copied into the missing cells. Include the four-cell check in the retrospective pilot only for an archive with genuine comparators, comparable dates and documented common measurements.

Let A and B be two pre-existing backgrounds. Label comparison cohorts within each background 0 and 1. For the a magnitude and b amplitude separately, estimate the descriptive interaction in change

```
C = (change in B1 − change in B0) − (change in A1 − change in A0).
```

Ask whether both corrected C values could be zero with the same gain and added shift for the two waves of a given eye. Share a gain across all eyes, within a background, within a cohort across backgrounds, within each of four cells, within each animal or within each eye. Keep the shift eye-specific and bounded. The background and cohort grouping assumptions are alternatives. Neither is a refinement of the other.

**Acceptance tests.** Recover an exactly zero interaction despite different changes in the two backgrounds. Show that one grouping can pass and another fail. Check permutation of the labels, arithmetic signs, unequal numbers of eyes, and agreement with independent exact arithmetic. Require all four cells and stable animal codes. Print only group summaries. Name an archive decision and conditions for stopping. No causality, clinical use, efficacy claim or external validation follows from this calculation.
