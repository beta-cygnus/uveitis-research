# Could recording corrections remove a four-cell interaction?

**First compare cohorts within each background.** In the fictional `background_mix` table, both A cells rise by 12 and 18 µV in the two waves. Both B cells fall by 12 and 18 µV. Cohort 0 has twice as many A records as B records and cohort 1 has the reverse mix. Pooling gives an apparent cohort difference of −8 and −12 µV. Both within-background differences are zero, so their interaction is zero without any correction.

The interaction is `(ΔB1 − ΔB0) − (ΔA1 − ΔA0)`. Each cell gives equal weight to its animals, divided equally over each animal's included eyes. The [24 fictional tables](cases.json) give six Boolean decisions apiece. A true result means some allowed recording corrections give a zero interaction simultaneously in a and b. This is a feasibility calculation. It cannot determine whether such corrections occurred.

## The gain assignment matters

| Case at G = 1.25, U = 0 | Common | Background | Cohort | Cell | Animal | Eye |
|---|---|---|---|---|---|---|
| `background_only_partition` | No | Yes | No | Yes | Yes | Yes |
| `cohort_only_partition` | No | No | Yes | Yes | Yes | Yes |
| `needs_cell` | No | No | No | Yes | Yes | Yes |

In the first row the final vectors in A0 and B0 are both (100,200), and those in A1 and B1 are both (200,400). The starting interaction is (45,90). Set reciprocal gain to 0.8 for A and 1.25 for B to match it exactly. A gain shared within each cohort makes the final interaction zero, missing the required starting value. Exchanging A1 and B0 reverses which grouping works. The two groupings must be checked separately.

## Independent replay

Run `python -B -S oracle.py` here to check all 144 decisions. Add `--print-json` to print the regenerated tables. Each row contains cell, animal, side, a₀, b₀, a₁, b₁. G and U are nonnegative decimal strings with G ≥ 1. The [standard-library implementation](oracle.py) uses exact rational arithmetic.

Give A0 and B1 positive weights, A1 and B0 negative weights. Both corrected amplitudes are h(w₁−u), with 1/G ≤ h ≤ G. Each eye may have its own shift −U ≤ u ≤ min(U,a₁,b₁). Enforce this clipping before averaging. The signed peak P = b−a can be negative.

1. In each group sharing h, sum the signed final P contributions to get p. Compute the smallest and largest possible signed a contributions, before multiplication by h, by choosing each eye's allowed offset endpoint according to its weight sign.
2. Equalizing the interaction in P fixes the sum of ph across groups to the starting P interaction. Begin each group at its smallest ph. Fill the remaining amount by raising ph in order of marginal a cost per unit of P. The cost is the group's lower a endpoint divided by p. Taking cheaper capacity first minimizes a because any exchange in the opposite order would cost at least as much. For the maximum use upper endpoints and reverse the order. When p is zero choose the extremal h directly.
3. If the starting a interaction lies between the two attainable values, interpolate the two solutions in h and hu. The offset bounds remain linear in these variables. Recover each u by division and recheck every corrected amplitude and both wave interactions exactly.

The other cases exercise unequal eye counts, bilateral gain sharing, signed peaks, exact limits and nonnegativity at an individual eye. The inputs contain no archived subject records.
