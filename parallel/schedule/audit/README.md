# Independent timing check

**Retain order A under the [predeclared rule](../PLAN.md).** At four slots B finished faster in four of four pairs, with median reductions of 3.896% in AB and 4.583% in BA. The median across all pairs was **4.146%**, short of 5%. The per-pair gains were 4.101%, 4.974%, 4.191% and 3.690%. The trial measured a schedule and browser-lock change together.

## How much can queue packing alone save?

For wall time T and n slots, let J be the sum of all recorded job durations. Then V = nT − J is unoccupied slot time, including any excluded wait on the browser lock. Even perfect packing of A’s unchanged durations cannot save more than V/(nT). The four ceilings were **3.959%, 4.327%, 3.820% and 3.623%**. Clearing the design threshold would require shorter job durations too.

Across pairs, the mean A − B saving was 0.83455 s. The reduction in V/4 contributed 0.72671 s (87.1%) and the reduction in J/4 contributed 0.10784 s. Median occupancy rose from 96.11% to 99.74%. All four slots were simultaneously active for a median 91.09% and 99.60% of wall time respectively. Browser overlap peaked at three jobs in A and one in B.

## Sensitivity of Amdahl’s estimate

For **B only**, median times over four blocks were 55.503, 31.434, 20.958 and 18.840 s. Four slots gave the lowest median, with 2.946× speedup by ratio of medians and 73.65% efficiency. The median of within-block ratios was 3.040×. The fitted f was 0.132694. Signed forecast errors are (predicted − observed)/observed.

| Fit on T1 and T2 | f | T3 error | T4 error |
|---|---:|---:|---:|
| Planned medians | 0.133 | +11.70% | +2.97% |
| Block 1 | 0.029 | +0.002% | +0.22% |
| Block 2 | −0.019 | −5.13% | −32.67% |
| Block 3 | 0.269 | +24.22% | +37.76% |
| Block 4 | 0.270 | +22.59% | +37.15% |

Of the two planned forecasts, only T4 passed ±10%. The separate block fits are exploratory. Block 2 gives a nonphysical f. Two-slot times moved from 26.59 and 26.42 s to 36.43 and 36.28 s. The first four-slot trial took 14.00 s versus 18.83–18.86 s thereafter. The log cannot attribute the shift to a specific cause.

In the B worker sweep, mean T4 − T1/4 was 3.878 s. Increased J contributed 3.838 s and increased V just 0.040 s after dividing by four. Job durations include waiting. These identities measure elapsed time for this queue, without measuring CPU utilization or predicting research productivity.

Run `python -B -S parallel/schedule/audit/audit.py` to check the [saved log](../fullqueue.json). The [independent script](audit.py) checks digests, order, counts and interval overlap across 25 runs including warm-up. It neither re-executes jobs nor authenticates the machine, archived tree or scientific outputs.
