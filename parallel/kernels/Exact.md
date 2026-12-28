# Faster exact bounds with the same witnesses

[Reference tree](https://github.com/beta-cygnus/uveitis-research/tree/843384548eb225cfb5515c33370971daec12f724) · [Fixed test plan](PLAN.md) · [Cross-version checker](compare.py) · [Boundary tests](test_exact.py)

The reference uses [the original recurrence](../../model/eyes.py) for a single animal and combines animals in order. For each final state and event count it retains the least ten-coordinate cost and the first witness at that cost. Replacing a prefix by a costlier prefix to the same state and count can never improve the answer. Future increments depend only on the states joined.

The candidate reuses tables of transitions for identical ordered state layers. It encodes one animal's ten nonnegative integer costs as a big-endian integer with a byte per coordinate. At most two eyes each contribute four points at a visit. Each cumulative coordinate is therefore at most 8 × 31 = 248 over 31 visits. With no carry into another byte, ordinary integer addition implements coordinate addition, and numeric order agrees with the original lexicographic comparison. Unpack **before** adding animals. Use the original recurrence for longer series, larger latent caps and unsupported curve values. This optimization targets the fixed integer model.

**Verification.** For the frozen workload, [the comparison](compare.py) matched 617 calls with 4,152 returned entries in order. It compared the complete scores, animal histories and four CSV files byte for byte. Six independent regression tests cover impossible layers, ties, all rule and restriction combinations and the transition from 248 to 256 at 32 visits. The original recurrence remains in the project.

In an exploratory isolated trial, the four original times were 6.4787, 6.4070, 6.5273 and 6.5564 seconds. Corresponding candidate times were 2.4087, 2.4180, 2.3795 and 2.3788. The ratio of medians was 2.72×. Later guard and cache changes are included in the full comparison. The isolated timing should not be used to predict whole-queue savings.
