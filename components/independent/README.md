# Independent check of the eye-interval bounds

Use Python 3.10 or later from the project root. The replay reads only [the numerical projection](../projection.csv) and prints 24 CSV rows. The test uses synthetic data only.

```text
python -B components/independent/graph.py
python -B components/independent/test_graph.py
```

**Question.** Across the six mice and weeks 1–12, count eye intervals with a score decline of at least `k` (D) and the subset with a structural increase of at least `k` in that eye (N). The [plan](../PLAN.md) specifies the four scores. The `all` analysis includes 132 eye intervals. The `declining` analysis admits both eye intervals only when the bilateral score also falls by at least `k`. Each eye must still qualify individually. In the two-point analysis all three tests use two points.

**States.** Each visit retains every feasible unordered pair of (structural grade, score). For the three grouped fundus components, each eye can take any integer from `three − upper` to `upper` because sums of integer intervals have no gaps. Every transition tries both eye alignments. A chain can be given consistent sides starting with either orientation and following each alignment. This preserves shared weeks without assigning observed identities. Excluded transitions contribute zero counts but still link visits.

Each nonstructural component has a 0–4 range. With structural cap 3 the four terminal sums of 5 require four grade-3 eyes and the sum of 6 requires two more. To meet the stated total of six such eyes, the remaining sum of 3 must split 1 and 2. The script checks the terminal sums before applying this shortcut. At cap 4 the terminal restriction is removed.

**Optimization.** A longest-path calculation finds count extremes. For a trial fraction a/b it separately minimizes or maximizes bN − aD and updates the trial to the resulting N/D until the optimum is zero (Dinkelbach’s method). All arithmetic is exact. Minimization starts at 1 and maximization at 0. Ties favor larger D, so D = 0 is never chosen when a positive denominator exists. If none exists the fraction is undefined. Each update improves the trial strictly until convergence over a finite set.

The `joint_min` and `joint_max` fields give extrema of N. Each `ratio_*_n`, `ratio_*_d` pair is attained together and remains unreduced. Compare ratios by cross multiplication if tie rules differ. Bounds can come from different histories. They describe possibilities under the model and do not estimate risk or identify an eye.

The tests check all 729 possible bilateral triples and compare all 24 settings with exhaustive labeled histories in a synthetic two-mouse example. Separate controls cover the terminal restriction and zero denominators.
