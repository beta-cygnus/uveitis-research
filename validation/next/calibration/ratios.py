"""Sharp uniform B0/A0 ceiling versus extra error on one Reg-2.3 marker."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
U, C = Q(20), Q(300)
R0 = Q(11924, 3973)
T = 1/(1+R0)
D = Q(31360, 2447)
E = Q(49360, 2483)

# Ranks in descending amplitude change, numbered from zero. Each row is
# (a8,b8,a10,b10,a12,b12), t. The first row has variable t = 1/(1+R).
EXAMPLE = (
    ("000011", None), ("111122", T), ("232233", T), ("343345", T),
    ("774456", T), ("885567", T), ("556600", Q(8, 25)), ("427784", Q(13, 32)),
    ("668899", Q(3, 10)), ("999978", T))


def require(ok, why):
    if not ok:
        raise ValueError(why)


def boxes(fields, shared):
    # In the construction translate both a ticks up and b ticks down
    # two pixels at weeks 8 and 10. Week 12 keeps the ticks fixed.
    result = []
    for j, (half, *centers) in enumerate(fields):
        shift = (-1, 1, -1, 1, 0, 0)[j] * half if shared else 0
        width = half if shared else 2*half
        result.append([(x+shift-width, x+shift+width) for x in centers])
    return result


def necessary(fields):
    x, y, a, b, _, _ = boxes(fields, False)
    m, n = a[0][0], b[0][1]
    N, M = -y[1][1], -x[-1][0]
    L = x[1][0]
    require(m-U == D and U-n == E and -U < n < U, "week-10 extrema")
    require(M > N > U > L > -N and y[0][0] > max(U, x[0][1]), "week-8 split")
    require(sum(hi <= -N for _, hi in y) == 9, "nine negative y")
    require(sum(lo >= L for lo, _ in x) == 2, "two large x")
    require((U+N)/(U-L) == R0, "necessary baseline ratio")
    # If d <= D+E/R0 then x10 >= x_min, so z=0 or z>0 is impossible.
    x_min = U-E/R0
    require(x_min > n and (x_min+U)/(n+U) > (M-U)/(N-U), "positive branch")


def check_slot(t, x, y):
    """At t<1/2 the feasible (z,u) polygon is bounded. Test its vertices."""
    require(T <= t < Q(1, 2), "ratio cap")
    lines = [(1, 0, -C), (1, 0, C), (0, 1, -U), (0, 1, U),
             (t, 1, x[0]), (t, 1, x[1]), (1-t, 1, y[0]), (1-t, 1, y[1])]
    for i, (a, b, c) in enumerate(lines):
        for h, k, v in lines[:i]:
            det = a*k-b*h
            if det:
                z, u = Q(c*k-b*v, det), Q(a*v-c*h, det)
                if (abs(z) <= C and abs(u) <= U and x[0] <= t*z+u <= x[1]
                        and y[0] <= (1-t)*z+u <= y[1]):
                    return
    raise ValueError("unattainable fixed slot")


def construction(fields):
    chart = boxes(fields, True)
    for k in range(6):
        require(sorted(int(row[k]) for row, _ in EXAMPLE) == list(range(10)), "reuse")
    for row, t in EXAMPLE[1:]:
        values = [panel[int(i)] for i, panel in zip(row, chart)]
        for j in (0, 2, 4):
            check_slot(t, *values[j:j+2])
    # Critical trajectory. For t in (0,T], match the other two visits at
    # their centers. Both z(t) and u(t) are monotone on the closed hull.
    for j, i in ((0, 0), (4, 1)):
        x, y = fields[j][i+1], fields[j+1][i+1]
        require(chart[j][i][0] <= x <= chart[j][i][1]
                and chart[j+1][i][0] <= y <= chart[j+1][i][1], "original centers")
        for t in (Q(0), T):
            z = (y-x)/(1-2*t)
            require(abs(z) <= C and abs(x-t*z) <= U, "endpoint")
    # Week 10 takes x=U-E/R and y=U-E. z=-E/(1-t), u=U.
    require(chart[2][0][0] == U+D and chart[3][0][1] == U-E, "shared extrema")
    require(E/(1-T) <= C, "gain bound")
    for r in (R0, Q(5), Q(10), E/(13-D), E/(Q("12.82")-D)):
        t = 1/(1+r)
        z = -E/(1-t)
        require(0 < t <= T and abs(z) <= C, "ratio range")
        require(t*z+U == U-E/r and (1-t)*z+U == U-E, "critical pair")
        require((U+D)-(t*z+U) == D+E/r, "extra allowance")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=HERE.parents[2])
    root = cli.parse_args().root.resolve()
    sys.path.insert(0, str(root/"validation/next/calibration"))
    from floors import records
    source = {}
    for (bar, w, reading, sign, p), unit, waves in records(root):
        if (bar, sign, p) == ("A", 1, 2):
            source[reading, w] = [(Q(half, unit), *(Q(z, unit) for z in reversed(values)))
                                  for half, *values in waves]
    for reading in ("disk", "earlier"):
        fields = sum((source[reading, w] for w in (8, 10, 12)), [])
        necessary(fields)
        construction(fields)
    print("PASS both readings, ten trajectories, shared calibration, C=300 and U=20")
    print(f"Uniform upper bound R >= {R0}. Additional d >= {D} + ({E})/R uV.")
    for d in (Q("12.82"), Q(13), Q(15), Q(20)):
        print(f"d={float(d):g} uV: minimum R = {max(R0,E/(d-D))}")


if __name__ == "__main__":
    main()
