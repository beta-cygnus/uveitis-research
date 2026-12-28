"""Offline aggregation of alternative side assignments, Sakata (2015) Tables 9 and 14."""
from itertools import product


def aggregate(histogram):
    """Histogram keys are unordered numbers of qualifying eyes under the two matchings."""
    options = [pair for pair,count in histogram.items() for _ in range(count)]
    return {(sum(x),sum(k>0 for k in x),x.count(2)) for x in product(*options)}


def run():
    a = aggregate({(0,0):3, (1,1):1, (2,2):2})
    b = aggregate({(0,0):3, (0,1):1, (1,2):1, (2,2):1})
    assert a == {(5,3,2)}
    assert b == {(3,2,1),(4,2,2),(4,3,1),(5,3,2)}
    print("Aggregate counts (eyes, people with any, people with both)")
    print("At least 20% fall",sorted(a))
    print("Over 30% fall",sorted(b))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    run()
