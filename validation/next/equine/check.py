"""Offline arithmetic for von Borstel et al. 2005, doi:10.21836/PEM20050102.

Selected factual readings only. See README.md for source pages and ambiguities.
The table comparisons use the same paper. No independent sampling is implied.
"""

# Table 1b, p. 16. Only the detachment subset of blind, recurrence-free
# horses 38–44. Unknown timing stays unknown, even where another finding is dated.
DETACHMENT = (
    (38, "R", "6wk"),
    (40, "L", "3mo"),
    (42, "R", None),
    (43, "R", "1d"),
    (44, "L", "3mo"),
)


def require(test, detail):
    if not test:
        raise ValueError(detail)


def check():
    # pp. 14–15. Three horses contributed two included eyes, all retained.
    require(53 + 3 == 56 and 56 - 6 == 50 and 53 - 6 == 47, "initial flow")
    # Table 1b caption and p. 15. Eyes 1–44 by horse number include three
    # bilateral horses. Count study eyes only, not every side listed.
    free = 44 + 3
    recurrent = len(range(45, 48))
    evaluable = free + recurrent
    require((free, evaluable) == (47, 50), "long-term status")
    blind_free = set(range(38, 45))
    ids = {horse for horse, _, _ in DETACHMENT}
    require(ids <= blind_free and len(ids) == len(DETACHMENT), "distinct horses")
    require(all(side in ("L", "R") for _, side, _ in DETACHMENT), "eye labels")

    # Table 2 p. 17 gives a within-source independent tally. Keep one
    # partial detachment with retained sight outside the blindness endpoint.
    free_det, free_cataract, recurrent_det, partial_sighted = 5, 2, 2, 1
    require(len(ids) == free_det, "detachment subgroup")
    require(len(blind_free) == free_det + free_cataract, "blind subgroup")
    blind_det = free_det + recurrent_det
    require(blind_det == 7 and blind_det + partial_sighted == 8, "detachment totals")
    require(len(blind_free) + recurrent == 10, "paper's blind category")
    late = sum(t in ("6wk", "3mo") for _, _, t in DETACHMENT)
    early = sum(t == "1d" for _, _, t in DETACHMENT)
    unclear = sum(t is None for _, _, t in DETACHMENT)
    require((late, early, unclear) == (3, 1, 1), "timing bins")
    return {
        "classified recurrence-free": (free, evaluable),
        "recurrence-free and blind": (len(blind_free), evaluable),
        "blind among recurrence-free": (len(blind_free), free),
        "blind with detachment among recurrence-free": (free_det, free),
        "missed by recurrence-only review among blind with detachment":
            (free_det, blind_det),
    }


if __name__ == "__main__":
    for label, (n, d) in check().items():
        print(f"{label} {n}/{d} ({n / d:.1%})")
    print("PASS timing among the five: three at >=6 weeks, one at day 1, one unclear")
