"""Separate measurement sensitivity using aggregate Utrecht publications only."""
from fractions import Fraction as F
from math import ceil, floor

# Brouwer et al., doi:10.1007/s10633-019-09733-3, Table 2.
# Median and third quartile, within-eye first/second amplitude, in hundredths.
RATIOS = {"LA b 0.3":(119,139), "LA b 1.0":(113,133), "LA b 3.0":(115,133),
          "LA b 10.0":(112,131), "30 Hz":(112,131)}


def bracket(n, median, q3):
    # A 20% fall means second/first <= 4/5, hence first/second >= 5/4.
    # Include both rounding endpoints. Linear empirical quantile rank 1+(n-1)p.
    if n < 2 or not (F(2*median+1,200) < F(5,4) < F(2*q3-1,200)):
        raise ValueError("Threshold not strictly bracketed")
    return n+1-ceil(1+F(3*(n-1),4)), n-floor(1+F(n-1,2))


def opacity(n, first, later):
    # (Newly flagged, unflagged at both), all possible cross-classifications.
    if not 0 <= min(first,later) <= max(first,later) <= n:
        raise ValueError("Impossible margins")
    return {(later-both,n-first-later+both)
            for both in range(max(0,first+later-n),min(first,later)+1)}


def run():
    for key, pair in RATIOS.items():
        low,high = bracket(400,*pair)
        assert (low,high) == (100,200)
        print(key, "if 400 evaluable pairs,", low, "to", high, "threshold crossings,",
              "at least", low-45, "in uveitic eyes")
    # Brouwer et al., doi:10.1111/aos.14401, Tables 3 and 4, worsened timing only.
    delayed = opacity(5,0,5)
    normal = opacity(5,2,1)
    total = {(a+c,b+d) for a,b in delayed for c,d in normal}
    assert total == {(5,3),(6,2)}
    print("Worsened timing, possible counts (new optical flag, unflagged at both)",sorted(total))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    run()
