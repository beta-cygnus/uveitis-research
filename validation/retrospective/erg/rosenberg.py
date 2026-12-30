"""Same-day comparison of two response ratios, Rosenberg et al., Eye (2025)."""
import argparse
import hashlib
from fractions import Fraction as Q
from pathlib import Path


# Each tuple gives minimum, lower quartile, median, upper quartile, maximum
# of the displayed log ratios, recorded as zero-based PNG row coordinates.
SOURCE = (
    ('systems', '2865dd681eb70a46d49084cf320c727869fd691fa3764e24e2f3a29886cea01d',
     (293, 270, Q('259.5'), 244, Q('194.5')),
     (Q('402.5'), 213, Q('198.5'), 177, Q('118.5'))),
    ('electrodes', '21e82bea77b59fab7223627982755c7217cb811539b47716e29c0410347b1930',
     (259, 253, Q('242.5'), 219, 171),
     (271, 262, Q('238.5'), 232, 204)),
)
TICKS = (26, 437)   # +2, -2


def read_box(image, left, dark):
    """Read one native-size amplitude box. The timing panel is excluded."""
    color = (0, 191, 196) if dark else (248, 118, 109)
    levels = []
    for y in range(7, 455):
        line = [image.getpixel((x, y)) for x in range(left, left + 46)]
        signal = sum((g-r if dark else r-g) > 2 for r, g, b in line)
        if signal:
            levels.append((y, line.count(color)))
    q3, m1, m2, q1 = (y for y, n in levels if n > 35)
    assert m1 + 1 == m2
    islands = []
    for y, n in levels:
        if not islands or y > islands[-1][1] + 1:
            islands.append([y, y])
        else:
            islands[-1][1] = y
    # Outliers are isolated four-row markers. Read their centers. Use the
    # furthest colored pixel where a whisker itself is the extreme.
    a, b = islands[0]
    c, d = islands[-1]
    high = a if a <= q3 <= b else Q(a+b, 2)
    low = d if c <= q1 <= d else Q(c+d, 2)
    return low, q1, Q(m1 + m2, 2), q3, high


def verify(path, source):
    from PIL import Image
    label, digest, flicker, dark = source
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with Image.open(path) as raw:
        im = raw.convert('RGB')
    assert im.size == (480, 480)
    grid = [y for y in range(7, 455) if im.getpixel((35, y)) == (235, 235, 235)]
    assert (min(grid), max(grid)) == TICKS
    assert read_box(im, 42, False) == flicker
    assert read_box(im, 98, True) == dark
    print(label, 'source pixels confirmed')


def bounds(source, radius):
    label, _, f, d = source
    span = Q(TICKS[1] - TICKS[0] + 2 * radius, 4)
    median = f[2] - d[2]  # difference in displayed values is reversed in pixels
    idx = 0 if label == 'systems' else 4
    extreme = f[idx] - d[idx]
    assert extreme + 2 * radius < 0
    # D_i = g_i + c_D + error_Di, F_i = g_i + c_F + error_Fi.
    # Under a common roster every order statistic of D - (c_D - c_F)
    # is within 2*E of the corresponding statistic of F.
    no_offset = -(extreme + 2 * radius) / (2 * span)
    with_offset = (median - extreme - 4 * radius) / (4 * span)
    assert 0 < with_offset <= no_offset
    print(label, f'+/-{radius} px', 'minimax residual floors per log ratio',
          f'common gain only >= {float(no_offset):.8f} ({no_offset})',
          f'plus fixed offsets >= {float(with_offset):.8f} ({with_offset})')
    if label == 'systems':
        # Additional check under 17 complete eyes and hinges at ranks 5 and 13.
        common = 13 + 13 - 17
        gap = (f[3] - d[1] - 2 * radius) / span
        assert gap > 0
        print('At least', common, 'of 17 eyes have dark minus flicker log ratio',
              f'>= {float(gap):.8f} ({gap})')
    return no_offset, with_offset


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O. The audit uses assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--panels', type=Path, nargs=2, metavar=('SYSTEMS', 'ELECTRODES'))
    args = parser.parse_args()
    for i, item in enumerate(SOURCE):
        if args.panels:
            verify(args.panels[i], item)
        for tolerance in (2, 4):
            floors = bounds(item, tolerance)
        expected = ((Q(203, 419), Q(309, 838)), (Q(50, 419), Q(21, 419)))
        assert floors == expected[i]
