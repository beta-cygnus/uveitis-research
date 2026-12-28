"""Offline arithmetic for Kiss et al. (2021), Fig 2B and Supplements 4, 8.
Original interpretation of plotted outcomes only. See README for assumptions.
"""
from fractions import Fraction as F
from statistics import mean


def require(valid):
    if not valid:
        raise ValueError("published-panel arithmetic differs from documented checks")


def paired(items):
    """Each unlabeled partition into unordered pairs exactly once."""
    if not items:
        yield ()
        return
    for i in range(1, len(items)):
        others = items[1:i] + items[i + 1:]
        for rest in paired(others):
            yield ((items[0], items[i]),) + rest


def extremes(rows, margin):
    # S8. Doubled pixel heights above zero. +/-margin pixels per dot.
    # Taller member first. Even at the largest margin no ranks can swap.
    h = tuple(1371 - y for y in rows)
    d = 2 * margin
    require(h[-1] > d and all(a - b > 2 * d for a, b in zip(h, h[1:])))
    # Pair members occur only once, so these extrema can be attained jointly
    # within a partition. The marker boxes are independent of printed moments.
    partitions = list(paired(h))
    least = min(sum(5 * (b + d) <= 4 * (a - d) for a, b in p) for p in partitions)
    most = max(sum(5 * (b - d) <= 4 * (a + d) for a, b in p) for p in partitions)
    return len(partitions), least, most


def flicker():
    # S8. Twice the approximate raster row for each dot, tallest first.
    # Only group membership used. Check consistency with rounded mean labels.
    groups = [
        ((579, 852, 1012, 1061), 33.1, (3, 1, 2)),
        ((408, 564, 662, 694, 934, 1021), 43.9, (15, 0, 3)),
    ]
    for rows, printed, expected in groups:
        uv = [F(1371 - r, 2) * F(80, 599) for r in rows]
        require(abs(float(mean(uv)) - printed) < 0.1)
        for margin in (0, 2, 4):
            require(extremes(rows, margin) == expected)
        n, low, high = expected
        print(f"S8 {len(rows)} eyes, approximate mean {float(mean(uv)):.2f} uV, "
              f"{n} partitions, {low}..{high} of {len(rows)//2} animals "
              "at <=0.8 within-pair ratio (0, 2 or 4 px)")
    # Proof using just the leading two squares. Use an extra +0.5 pixel
    # common zero shift, which maximizes the smaller/larger ratio here.
    bound = F(2 * (686 - 426 + 4), 2 * 686 - 579 - 8)
    require(bound < F(4, 5))
    print(f"Highest square, worst ratio to any partner <= {float(bound):.3f}")


def terminal():
    # Fig 2B. A055 right red triangles, left blue squares.
    # S4 central region. Right blue circle. Doubled top-down row coordinates.
    month = ("16", "17.5", "19", "21")
    right = (1, 1, 2, 1)
    left = (2, 1, F(1, 2), 1)
    rows = (539, 590, 550, 537)
    um = [F(829 - r, 383) * 400 for r in rows]
    print("Fig 2B and S4, month, right / left cell grades, right central um")
    for t, r, l, y in zip(month, right, left, um):
        print(t, r, l, f"{float(y):.1f}")
    require(right[-2] > right[-1] and left[-2] < left[-1])
    require(right[-2] + left[-2] > right[-1] + left[-1])
    change = um[-1] - um[-2]
    for margin in (2, 4):
        radius = F(4 * margin * 400, 383)
        require((change > radius) == (margin == 2))
        print(f"19 to 21 months, +/-{margin} px per center, "
              f"{float(change-radius):+.1f}..{float(change+radius):+.1f} um")
    require(abs(um[-1] - um[0]) < F(4 * 2 * 400, 383))


if __name__ == "__main__":
    terminal()
    flicker()
    print("PASS plotted eye and pairing checks")
