"""Exact aggregate checks for Tian 3DMOCT, using only published rates."""
from fractions import Fraction
from itertools import product

N = 43
# Table 3.1, rates in hundredths of a percent, mean seconds per pair.
MAIN = {"SRWCR": (0, 1257), "3D-SGR": (0, 480), "GDB-ICP+Z": (0, 248),
        "GFEMR+Z": (0, 191), "Harris-PIIFD+Z": (1860, 218),
        "VOTUS+Z": (2326, 865), "CD": (3721, 1120), "AWVGD+CD": (7209, 1131)}


def counts(rate, scale=10000):
    return [i for i in range(N + 1) if round(Fraction(i * scale, N)) == rate]


def bounds(a, b, k):
    """Additional successes when a fixed k of N-a failures get one try at B."""
    assert 0 <= k <= N-a and 0 <= b <= N
    # Enumerate B success counts among A successes, retried and untried failures.
    recovered = [y for x in range(a + 1) for y in range(k + 1)
                 if 0 <= b-x-y <= N-a-k]
    assert set(recovered) == set(range(max(0, b+k-N), min(k, b)+1))
    return min(recovered), max(recovered)


def verify():
    methods = {}
    for name, (rate, _) in MAIN.items():
        methods[name], = counts(rate)
    assert list(methods.values()) == [0, 0, 0, 0, 8, 10, 16, 31]
    assert [counts(r) for r in [3721,3488,3256,3721,3721,3721]] == [
        [16],[15],[14],[16],[16],[16]]
    assert counts(38, 100) == counts(1627) == []
    assert [i for i in range(N+1) if i*10000//N == 1627] == [7]
    best = methods["AWVGD+CD"]
    print("Method | successes | added after combined | reverse | modeled seconds C-first / C-last")
    for name, a in methods.items():
        if name == "AWVGD+CD":
            print(name, a, "-", "-", "-", sep=" | ")
            continue
        c, other = MAIN["AWVGD+CD"][1], MAIN[name][1]
        first, last = N*c + (N-best)*other, N*other + (N-a)*c
        print(name, a, bounds(best, a, N-best), bounds(a, best, N-a),
              (first, last), sep=" | ")
        assert bounds(best, a, N-best)[0] == 0
        assert min(k for k in range(N-a+1) if bounds(a, best, k)[0]) == 13
        assert (first > last) == (name == "Harris-PIIFD+Z")
    assert bounds(16, 31, 27) == (15, 27) and bounds(31, 16, 12) == (0, 12)
    for a, b in product(set(methods.values()), repeat=2):
        for k in range(N-a+1):
            bounds(a, b, k)
    sizes = [13, 7, 12, 11]
    assert sum(sizes) == N and 52 + N == 95
    feasible = [x for x in product(*(range(s+1) for s in sizes)) if sum(x) == best]
    ranges = [(min(col), max(col)) for col in zip(*feasible)]
    assert ranges == [(1, 13), (0, 7), (0, 12), (0, 11)]
    assert min(sum(x[:2]) for x in feasible) == 8
    print("Combined successes possible by Set 1 through Set 4:", ranges)


if __name__ == "__main__":
    verify()
