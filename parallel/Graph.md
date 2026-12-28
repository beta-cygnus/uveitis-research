# Can four agents finish the dependency graph in fewer steps?

For the complete 65-task graph, see [the combined proof](Combined.md) and [transfer costs](Cost.md).

**Sixteen steps is optimal for this one scheduling model.** The [diagram](../Task-Graph.svg) shows all 57 new tasks. Read each row as a simultaneous batch. The first column follows one longest chain. The numbers under a task are the earlier tasks that enable it, omitting repeated paths. The [full register](../tasks.csv) retains the original edges, and [the detailed graph](../TASKS.md) includes all 81 edges after those repeated paths are removed.

This calculation assumes each task takes one equal step on any available agent, with no switching costs or resource conflicts. Earlier completed tasks are available at the outset. The three unresolved evidence questions depend on observations outside this schedule. The model excludes them. Real tasks vary in length, some were defined during the research and some require specific expertise. This calculation is a reproducible capacity check, separate from the observed timing of code.

## Lower bound and a schedule attaining it

The final release Y11 requires every other task directly or through a dependency. With P agent slots, 56 earlier tasks therefore need at least ceil(56/P) steps, followed by at least one release step. There is also a chain of 16 tasks, each depending on the one before it.

```text
Y04 → Y13 → Y15 → Y21 → Y23 → Y27 → Y35 → Y38
  → Y40 → Y43 → Y29 → Y47 → Y49 → Y52 → Y54 → Y11
```

The larger of these two bounds is unavoidable. At each step, schedule eligible tasks in order of longest remaining chain first and use smaller task numbers to resolve ties. On **this graph** the resulting schedules attain each lower bound, certifying optimality. The rule need not be optimal on other graphs.

| Available agents including the lead | Minimum steps | Achieved | Idle agent-steps | Modeled speedup |
|---:|---:|---:|---:|---:|
| 1 | 57 | 57 | 0 | 1.00× |
| 2 | 29 | 29 | 1 | 1.97× |
| 3 | 20 | 20 | 3 | 2.85× |
| 4 | 16 | 16 | 7 | 3.56× |

Four agents fill 57 of 64 available agent-steps, or 89.1%. Even unlimited capacity cannot beat the chain of 16 under these assumptions. To shorten this modeled path would require changing the duration, granularity or genuine dependencies of the work.

## What was measured

[Observed assignment overlap](Work.md) supports concurrent research but supplies no matched serial discovery run. The [prespecified Amdahl experiment](schedule/Results.md) measures local verification workers. Its fitted fraction comes from timings. Dividing the length of a dependency chain by the number of tasks would estimate a different quantity. The [new comparison](kernels/README.md) tests faster algorithms independently of worker count.

Run `python -B -S parallel/dag.py`. It reads the status and prerequisites directly, checks that active and completed tasks have completed parents, verifies the archived file paths and recovers the lower bounds, job coverage and schedules. It also checks the [four-agent assignment](waves.csv). The owner column records the responsibility for the research. A slot in this scenario may be filled by any agent.
