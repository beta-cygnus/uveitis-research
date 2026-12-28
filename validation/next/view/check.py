"""Factual checks on Edmond et al. Fig 2 and Corey et al. Table 3.

No images required. Inputs are manual readings, not an eye-level dataset.
Optional --source DIR checks the exact public files, without network access.
"""

import argparse
import hashlib
from fractions import Fraction as F
from pathlib import Path


def require(test, label):
    if not test:
        raise ValueError(label)


def rabbit(error):
    """Uniform net read tolerance along each axis, in native JPEG pixels."""
    n, high, low = 62, 10, 52
    require(n == high + low, "CCT strata")
    # Figure 2A (739 x 193 px), zero-based. Two distinct high aqueous marks.
    marks = ((242, 139), (262, 140))
    # Five isolated markers on 2B at different coordinates. Only y is needed.
    retained = ((696, 23), (580, 72), (566, 79), (478, 87), (510, 100))
    # Table 2 means and maximum. Allow half of the last printed decimal unit.
    lo_x, hi_x = n * F("132.85"), n * F("132.95")
    lo_y, hi_y = n * F("55.95"), n * F("56.05")
    dx, dy = F(2500, 320 - 75), F(500, 143 - 11)
    x_min = sum((x - 75 - error) * dx for x, _ in marks)
    x_max = sum(min(F("1904.45"), (x - 75 + error) * dx) for x, _ in marks)
    y_min = sum(max(0, (143 - y - error) * dy) for _, y in marks)
    y_max = sum((143 - y + error) * dy for _, y in marks)
    all_min, all_max = lo_x - hi_y, hi_x - lo_y
    pair_min, pair_max = x_min - y_max, x_max - y_min
    require(0 < pair_min <= pair_max < all_min, "pair contribution")
    share = pair_min / all_max, pair_max / all_min
    rest = (all_min - pair_max) / (n - 2), (all_max - pair_min) / (n - 2)
    # Only below this line do both 2A extremes have to belong to the 10.
    # All unidentified readings are nonnegative. No upper limit on other x
    # or lower limit on other y is inferred from the visible marker count.
    retained_y_min = sum((143 - y - error) * dy for _, y in retained)
    high_min = (x_min - (hi_y - retained_y_min)) / high
    low_max = ((hi_x - x_min) - retained_y_min) / low
    require(high_min * high + low_max * low == hi_x - hi_y, "signed partition")
    return (*share, *rest, high_min, low_max, high_min - low_max)


def verify():
    normal = rabbit(4)
    wide = rabbit(8)
    for e, (a, b, r, s, h, l, d) in ((4, normal), (8, wide)):
        require(F(".70") < a < b < F(".78") and 17 < r < s < 24, "extremes")
        require(h > 116 and l < 70 and d > 46, "conditional stratum gap")
        print(f"+/-{e} px   two-marker signed share {float(a):.2%}..{float(b):.2%}"
              f"   remaining 60 mean {float(r):.3f}..{float(s):.3f}")
        print(f"conditional mean bounds   high >= {float(h):.4f}"
              f"   low <= {float(l):.4f}   high-low >= {float(d):.4f}")
    require(normal[4] > 132 and normal[5] < 67 and normal[6] > 65, "main bounds")
    print(f"CCT >=470 outside haze reports   at least {10 - 5} sessions")
    # Corey Table 3. Examination-level counts do not pair across dates.
    require(round(1764 / 1939 * 100, 1) == 91.0, "parameter equality")
    require(round(24 / 94 * 100, 1) == 25.5, "total equality")
    print(f"duplicate exams   94*21 - 1939 = {94 * 21 - 1939} unaccounted slots")
    print("PASS published count cross-check and conditional bounds")


def check_source(directory):
    hashes = {
        "i1552-5783-57-9-OCT184-f02.jpg": "3db49601cc9c7f035153dba4adabdc1198232e1c2b11473bffb779c39ad45f6d",
        "i1552-5783-57-9-OCT184-t01.jpg": "a54f41ca59c6a4eba5c67ed43864101ba6cb64fc2a4c1c37a5a528f5ecc9a579",
        "i1552-5783-57-9-OCT184-t02.jpg": "0dac723897fdae4f7801dbd29c1148b09038e9f03a8e0023aab3df58ac498dd5",
        "tvst-11-8-17_s001.docx": "fa2d2c03606ee4dd694c8a581b61c1059d7c0edd2503861a7738f83cce780052",
    }
    for name, digest in hashes.items():
        require(hashlib.sha256((directory / name).read_bytes()).hexdigest() == digest, name)
    print("PASS four public source hashes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    if args.source:
        check_source(args.source)
    verify()
