# Exact checks for the two-wave calculator

These are [56 synthetic checks](cases.json), supplied as **28 input pairs in two gain modes**. They are tests of arithmetic and feasibility. They contain no linked animal observations. Run `python -B -S generate.py` here. The program rebuilds the expected values, verifies every feasible case by substitution and checks infeasibility and strict improvement by eliminating linear inequalities with exact fractions.

* Each series `R` or `V` contains positive a and b at baseline, followed by positive a and b at the later visit, all in µV. The signed peak above baseline is b−a and can be negative or zero. The measurement gain lies in [1/G,G]. In shared mode the same gain must work in both groups.
* A single net offset per group applies to both later amplitudes. Their corrected values equal (measured − offset) / gain. For each wave, require the corrected change to agree between groups. The objective is to minimize the larger absolute offset.
* Parse number strings as exact decimal or fractional values. `U` is the unconstrained minimum. A null value means no permitted gains can satisfy the signed peak equation even with unlimited shifts. When both corrected a and b must remain nonnegative, use `U_nonnegative` if present, otherwise `U`. This permits zero at the boundary. Strict positivity would require separate treatment.

Of the 56 cases, 16 are infeasible and 11 permit zero shift. Twelve need a larger shift once nonnegative corrected amplitudes are required. For example, at unit gain, R = (100,110,5,15) and V = (1,11,1,11) require a 95 µV difference in offsets. Splitting that evenly gives a negative corrected V a. The smallest feasible bound is 94 µV with V offset +1 and R offset −94.

## Independent check

Use inverse gains x for R and y for V. Subtraction eliminates the common trough offset, so the corrected signed peak changes must agree. Write M for y times the measured later V b minus x times the measured later R b, minus the initial V−R b difference. Then M = y uV − x uR. Let CR, CV be the smaller of the two later wave magnitudes in each group.

For fixed gains, the minimum bound is |M|/(x+y). Nonnegative corrected waves add the lower bounds (M−y CV)/x and (−M−x CR)/y. The maximum of the three is attainable by saturating the required positive offset at its group limit when necessary. The feasible gain set is a closed rectangle intersected with the peak equality and any shared-gain constraint. The ratio to minimize is linear fractional on each region cut by M = 0, M = (x+y) CV and M = −(x+y) CR. All denominators are positive, so it suffices to check region vertices.

For a separate global check, express feasibility at a proposed bound as affine inequalities on x,y. A strictly smaller bound exists exactly when the offset inequalities are simultaneously strict while the gain restrictions remain closed. [The checker](generate.py) tests that possibility using Fourier–Motzkin elimination. No numerical optimizer, browser or application code is required.
