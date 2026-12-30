# Timing the two-wave check

30 December, after the first functional enumeration. The [earlier plan](Timing.md) concerned a different program. This follow-up times the actual joint comparison requested for acceleration.

* Use the same 60 complete controls at +0.3, both chart readings, nominal and ±4 pixels, three gain caps, both weeks and all five net bounds. Every run checks all 144 panel rows against [the reference](population.csv). Exclude web, researcher time and the independent sample audit. Keep input and case construction, process launch and shutdown, counting, aggregation, result checks and a digest inside the timed interval.
* Run one, two, three and four fresh local Node processes in three rotated orders after a preparation run. Use fixed disjoint stripes of the first group. Retain every measurement, including slow observations. Predict the ideal from serial preparation and reduction time at one worker. Fit the effective fraction at two and test the held-out four-worker median. No clipping. Report medians, range, efficiencies and discrepancies. Use the smallest pool within 5% of the best median.
* Profile the serial checks independently. If a change to the algorithm can avoid work while preserving the same decisions, require identical complete outputs and rerun a balanced comparison. Keep computational speed and agent scheduling separate.
