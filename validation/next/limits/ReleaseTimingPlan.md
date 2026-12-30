# Timing plan for the expanded Bristol replay

The earlier [56-command timing experiment](Queue.md) is complete. The worksheet, conditional chart checks and source transcriptions now need 75 commands including a browser. During development the 72-command check took about 22 seconds with four slots. We used individual durations from that run to place longer checks near the front of [the current queue](check_all.py). We have seen those development results. We will measure the final order separately on a fixed public copy.

## Comparison

* Run all 75 commands, including the offline Chromium pass. Verify the roster and exit status every time. Exclude downloading, package building, human reading and earlier project suites.
* Keep one command per slot. Use the same machine and one numerical thread per process. The wall timer includes launching the parent Python command, child processes, browser and output checks.
* One untimed warm-up with four slots, then three rounds. Run slots 1, 4, A, 2, 3 then A, 3, 4, 1, 2 then 2, 1, 3, A, 4. A uses four slots with the later checks simply appended. All other conditions start the expected longer checks early.
* Report min, median and max wall time, speedup relative to one slot and efficiency. Use the smallest pool among those within 5% of the fastest median. Retain early scheduling if the four-slot median improves over A. Report each paired difference even if a round reverses direction.
* Fit Amdahl's serial fraction using the one- and two-slot medians only. Predict the other two medians without refitting. Report prediction errors relative to observations and compare with the earlier 3.12× software ratio. A fixed fraction can fail because the jobs are uneven or because their own durations change. Treat the two longest commands as indivisible for this experiment.

This is a small local timing exercise. Occupied subprocess slots can include waiting. External searches, the speed of research agents and biological validity are outside the measurement. The [dependency graph](Schedule.md) has its own lower bound.
