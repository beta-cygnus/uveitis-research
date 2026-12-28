# Does handing off both timing tasks still save time?

**Only one transfer helps when the recipient needs an extra step for each task.** Moving either timing task from Lead to Rodent saves one of 22 steps (4.55%). Moving both saves none. If Lead also spends one step on each handoff, keeping the original assignments is just as fast.

| Extra time per transfer | Keep both | Move Y06 | Move Y10 | Move both |
|---|---:|---:|---:|---:|
| Recipient spends one step | 22 | 21 | 21 | 22 |
| Lead and recipient spend one step together | 22 | 22 | 22 | 22 |
| Lead spends one step, then recipient spends one | 22 | 22 | 22 | 22 |

These are exact minima for the [65-task graph](Combined.md) under the stated assumptions. The [earlier calculation](owners/README.md) still applies when transfers are free. In that case moving both timing tasks reduces the full schedule from 22 to 20.

## Why the gain disappears

Y06 checks the fixed queue and Y10 audits parallel work. Only these assignments may change, both to the same recipient. For k transfers, Lead retains 18 − k original Y tasks including Y11, the final Y step. Rodent has 13 original tasks and needs two steps for each incoming task, setup followed immediately by execution. **All of this recipient work must finish before Y11.** Add the four Z steps after Y11. The total therefore cannot be shorter than

```text
4 + max(18 − k, 13 + 2k + 1).
```

The extra 1 reserves Y11. Two transfers occupy Rodent for 17 steps before that release, so the complete schedule still needs at least 22. If Lead must also participate in each handoff, the first term inside the maximum becomes 18 − k + k = 18, even when both workers prepare together.

## How to check

Run `python -B -S parallel/overhead.py --show`. The [checker](overhead.py) verifies the original schedule and nine schedules attaining the bounds. For example, in the Y06-only recipient case, Rodent completes Y37 and Y44 at steps 9 and 10, prepares at 11, then completes Y06 at 12. Lead completes Y10 at 13 and Y11 at 17. The last Z task finishes at 21.

In the output, R and L followed by a number mark setup time for Rodent and Lead. Setup only starts after the original prerequisites finish. In the shared variant, Lead and Rodent prepare together immediately before execution. In the sequential variant, Lead prepares immediately before Rodent. All other assignments and prerequisites stay fixed. The model assumes one task per worker per step, and both timing tasks are within the recipient’s skills. It does not estimate actual coordination costs or evaluate other potential recipients.
