"""Illustrative arithmetic only. No animal measurements, statistical model or clinical rule."""
from fractions import Fraction
from itertools import product


def sign(x):
    return (x > 0) - (x < 0)


def midpoint(previous, following):
    return Fraction(previous + following, 2)


def check():
    # Three invented visits. Two fundus components count quadrants from 0 to 4.
    # The other two components are zero as a construction.
    haze = (2, 4, 2)
    visible = (True, False, True)  # Explicitly specified, not inferred from haze.
    start, finish = (0, 0), (2, 2)
    assert visible == (True, False, True)
    filled = tuple(midpoint(a, b) for a, b in zip(start, finish))
    assert filled == (1, 1)
    x, y, z = sum(start), sum(filled), sum(finish)
    assert y == midpoint(x, z) == 2 and 2*y - x == z
    assert (haze[0]+x, haze[1]+y, haze[2]+z) == (2, 6, 6)
    # Alternative interpretation, averaging the whole composite.
    assert midpoint(haze[0]+x, haze[2]+z) == 4
    # Vary both hidden components without changing any available observation.
    possibilities = set()
    for a, b in product(range(5), repeat=2):
        secret = a + b
        fundus_delta = z - secret
        total_delta = haze[2] + z - (haze[1] + secret)
        possibilities.add((fundus_delta, total_delta))
    assert possibilities == {(4-k, 2-k) for k in range(9)}
    assert {sign(x) for x, _ in possibilities} == {-1, 0, 1}
    assert {sign(y) for _, y in possibilities} == {-1, 0, 1}
    assert {x for x, y in possibilities if y == 0} == {2}
    assert not any(a and b for a, b in zip(visible, visible[1:]))
    print("PASS. Fictional subtotal fill gives totals 2, 6, 6. Whole-score fill gives 2, 4, 6.")
    print("Hidden-to-last changes can span -4 to 4 for fundus and -6 to 2 for total.")
    print("Adjacent visible pairs 0. No observed tie across the gap.")


if __name__ == "__main__":
    check()
