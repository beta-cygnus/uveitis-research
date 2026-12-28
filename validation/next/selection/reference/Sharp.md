# Do opposite errors in fellow eyes protect the conclusion?

**No, in this fixed example.** The simple counting bound is attainable even when a baseline difference shifts the two eyes oppositely at every visit and the plotted error bars constrain the pairing. Keep the eye-level reference with the amplitude.

Take the [reference example](README.md) for the first [Shayan et al.](https://doi.org/10.1016/j.exer.2026.111312) series. We keep its exact readings, including six eye slots within 5 µm of week-0 thickness at week 12. An eye counts if its own dark b-wave amplitude falls below its own baseline at **both weeks 8 and 12**. The last columns require a fall of at least 50 µV at each. Each range gives all attainable integer counts separately.

| Allowed week-0 gap between fellow eyes, µV | Any fall, eyes | Mice | ≥50 µV, eyes | Mice |
|---:|---:|---:|---:|---:|
| 0 | 3–6 | 2–5 | 2–6 | 1–5 |
| 20 | 3–6 | 2–5 | 1–6 | 1–5 |
| 40 | 3–6 | 2–5 | 0–6 | 0–5 |
| 100 | 2–6 | 1–5 | 0–6 | 0–5 |
| 120 | 1–6 | 1–5 | 0–6 | 0–5 |
| 140 | 0–6 | 0–5 | 0–6 | 0–5 |

If each plotted change uses its own eye's baseline, use the first row regardless of the gap. The remaining rows test a hypothetical bilateral reference. These are feasibility ranges for a specific assignment of repeated thickness markers, **not** a tightening of the [main result](../README.md) with unresolved slots and chart uncertainty. No observations were newly linked.

## Why the bound is tight

With gap at most G, an eye's true loss is its plotted loss plus a fixed offset in [−G/2, G/2]. Its fellow receives the opposite offset. Each of the six eyes avoiding a persistent deficit must use a distinct marker at one or both visits. Give each eye the most favourable correction and take the six smallest of the 20 plotted losses. Only three are positive, approximately 20.4200, 59.1141 and 67.5945 µV. After subtracting G/2, count those still satisfying the threshold. This is a lower bound. The mouse floor is at least half the eye floor rounded up.

The eye floor drops by one at each gap of approximately **40.84, 118.23 and 135.19 µV** for strict loss, and just above **18.23 and 35.19 µV** for loss ≥50 µV. Exact equality removes a strict loss but retains a ≥50 µV event. The numbers reflect arithmetic on the fixed readings, without an estimate of measurement precision.

Run `python -B -S sharp.py` here. Among 945 ways to pair ten labelled slots per panel, the script admits 96 thickness, 204 week-8 and 113 week-12 electrical partitions with both SEM tips within one pixel. It constructs all marginal counts using relabellings of **just one** admissible partition per panel. It checks opposite offsets at every threshold boundary and between boundaries. Offsets used at a gap of 140 µV remain allowed above that. There is no need to search every cross-panel combination once the universal limits have witnesses. Week 10 can retain its example assignment. Neither unique eye labels nor the authors’ repeated-measures tests are reconstructed.
