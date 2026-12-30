"""Sensitivity to sharing one DA10/LA3 multiplier across Sourd's two animals."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path

HASH = 'b5e388b9f4053e598a6bfd0a4cdea12f4504acdfe6103d7a59fe67429edd5c35'
EYES = ('1R', '1L', '2R', '2L')
ORDER = (('DA10', '10'), ('LA3', '0'), ('DA10', '0'), ('LA3', '10'))


def read(path):
    raw = path.read_text(encoding='utf-8-sig')
    assert sha256(raw.encode()).hexdigest() == HASH
    data = {}
    for row in csv.DictReader(raw.splitlines()):
        if row['signal'] not in ('DA10', 'LA3'):
            continue
        key = row['animal'] + row['eye'], row['signal'], row['week'], row['row']
        assert key not in data
        data[key] = (row['response_uv'], row['a_uv'])
    assert len(data) == 48
    return data


def interval(s):
    v = F(s)
    half = F(1, 20 if '.' in s else 2)
    return v - half, v + half


def levels(data, key, tag, field, stress):
    values = data[key + (tag,)]
    bands = []
    for j in range(1 if field == 'b' else 2):
        if stress:
            lo, hi = interval(values[j])
            # Even if summary is a rounded arithmetic mean, each chosen endpoint
            # is feasible with an appropriate value of the unselected repeat.
            lx, hx = interval(data[key + ('summary',)][j])
            ly, hy = interval(data[key + ('2' if tag == '1' else '1',)][j])
            assert lo + hy >= 2 * lx and hi + ly <= 2 * hx
        else:
            lo = hi = F(values[j])
        bands.append((lo, hi))
    # The printed a component is negative. For P add it to the same row's b.
    result = tuple(map(sum, zip(*bands)))
    assert 0 < result[0] <= result[1]
    return result


def dark_over_light(data, eye, field, mode):
    """Each entry is the attainable interval X = Q_DA10 / Q_LA3 for one selection."""
    rows = ['summary'] if mode == 'summary' else ['1', '2']
    result = {}
    for tags in product(rows, repeat=4):
        a, b, c, d = [levels(data, (eye, s, w), tag, field, mode == 'stress')
                      for (s, w), tag in zip(ORDER, tags)]
        result[tags] = (a[0]*b[0]/(c[1]*d[1]), a[1]*b[1]/(c[0]*d[0]))
    return result


def minimum_spread(group):
    high = max(min(box[0] for box in choices.values()) for choices in group)
    low = min(max(box[1] for box in choices.values()) for choices in group)
    assert high > low
    # Avoid convexifying gaps between alternative numbered choices.
    for choices in group:
        assert any(x <= high and y >= low for x, y in choices.values())
    return high / low


def run(data):
    for field, mode in product(('b', 'P'), ('summary', 'numbered', 'stress')):
        x = [dark_over_light(data, eye, field, mode) for eye in EYES]
        for label, start in (('NHP1', 0), ('NHP2', 2)):
            right, left = x[start:start+2]
            spread = minimum_spread([right, left])
            assert 1 / spread == max(l[1] / r[0] for r, l in
                                     product(right.values(), left.values()))
            same = min(right[t][0] / left[t][1] for t in right)
            assert same >= spread
            print(field, mode, label, 'max double ratio', 1/spread,
                  f'g {float(spread)**0.25:.9f}, bilateral index g {float(same)**0.25:.9f}')
        spread = minimum_spread(x)
        assert spread == minimum_spread([x[1], x[2]])
        # A bilateral-choice witness also exists at the common-signal optimum.
        lo = max(box[1] for box in x[1].values())
        hi = min(box[0] for box in x[2].values())
        for right, left in (x[:2], x[2:]):
            assert any(max(right[t][0], left[t][0]) <= hi and
                       min(right[t][1], left[t][1]) >= lo for t in right)
        print(field, mode, 'common signal, 1L vs 2R', 1/spread,
              f'g {float(spread)**0.25:.9f}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O. The audit uses assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--records', type=Path, default=Path(__file__).with_name('records.csv'))
    run(read(parser.parse_args().records))
