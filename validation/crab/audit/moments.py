"""Independent terminal overlap check. Synthetic witnesses only, no reconstructed rows."""
from fractions import Fraction as F
from math import sqrt

# Day 14 from left to right. Number of rats, positive dots, height and upper whisker (px).
BARS = [(4, 4, 209, 64), (5, 1, 31, 13), (5, 1, 63, 31)]
EYE = (0, .5, 1, 2, 3, 4)


def check(ok):
    if not ok:
        raise ValueError("Moment check failed")


def lower(tol, use_se):
    forced = []
    for n, positives, bar, arm in BARS:
        # Use the least favorable height and scale for a clinical mean below one.
        max_mean = F(bar+tol, 208)
        if not use_se:
            all_low = n*max_mean < 1
            one_low = max_mean < 1
        else:
            all_low = F(bar+tol + (n-1)*(arm+tol), 208) < 1
            one_low = F(bar+tol - (arm-tol), 208) < 1  # numerators positive here
        forced.append(positives if all_low else int(one_low and positives == n))
    return forced


# For each synthetic example, target eye grades come first, fellow-eye grades second.
# Structural positives occupy the first h slots by construction. Slot labels are arbitrary.
LOW = [([.5, 2, 2, 3], [0, 0, 0, .5]),
       ([0, 0, .5, .5, .5], [0, 0, 0, 0, 0]),
       ([0, 0, .5, 1, .5], [0, 0, 0, 0, 1])]
HIGH = [([.5, 0, 0, .5], [0, 2, 2, 3]), LOW[1], LOW[2]]
MEANS = [([2]*4, [0]*4), LOW[1], ([2, 1, 0, 0, 0], [0]*5)]


def witness(eyes, use_se):
    result = []
    for (n, h, bar, arm), (right, left) in zip(BARS, eyes, strict=True):
        check(len(right) == len(left) == n and all(x in EYE for x in right+left))
        x = [(r+l)/2 for r, l in zip(right, left)]
        m = sum(x)/n
        e = sqrt(sum((v-m)**2 for v in x)/(n*(n-1)))
        check(abs(209*m-bar) <= 3 and (not use_se or abs(209*e-arm) <= 3))
        result.append(sum(v < 2 for v in right[:h]))
    return result


def sd_mismatch():
    # In bar 2 only one sum of the five quarter-unit rat grades is possible at +/-4 px.
    n, _, bar, arm = BARS[1]
    sums = [q for q in range(16*n+1) if F(bar-4, 210) <= F(q, 4*n) <= F(bar+4, 208)]
    check(sums == [3])
    # Splitting 3 single quarter units as evenly as possible gives 0,0,1,1,1.
    min_var = F(3*n-3**2, 16*n*(n-1))
    check(min_var > F(arm+4, 208)**2)


def main():
    for tol in (3, 4):
        check(lower(tol, True) == witness(LOW, True) == [1, 1, 1])
        check(lower(tol, False) == witness(MEANS, False) == [0, 1, 0])
    check(witness(HIGH, True) == [4, 1, 1])
    sd_mismatch()
    print("PASS Conditional overlap with SE 3-6, means only 1-6, SD conflicts with second bar on grid.")


if __name__ == "__main__":
    main()
