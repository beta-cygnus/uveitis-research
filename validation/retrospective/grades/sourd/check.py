"""Check manually read Sourd Figs S3/S4. Python standard library, exact before display."""
import argparse
import csv
import hashlib
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from typing import NamedTuple

EYES = ('1R', '1L', '2R', '2L')
PANELS = ('DA0.01', 'DA3', 'DA10', 'LA3')
PEAKS = PANELS[1:]
FIELDS = ('a_ms', 'a_uV', 'b_ms', 'b_uV')
SOURCE_SHA = '02e7e915eb12bf2965b040323ec61374432bc5c76904fc87067d9fdb0fcfa78e'
PUBLIC_SHA = 'b5e388b9f4053e598a6bfd0a4cdea12f4504acdfe6103d7a59fe67429edd5c35'
READ_SHA = '32930ea32b21c6c11aeacda755114c85683f14503ba54bee285e1ce3f144cd50'
EXTRA_SHA = '0e23b5d3972b073e68622528b85c1e72af8d17b7b697925bc47aea7011eb33f4'


class Box(NamedTuple):
    lo: Q
    hi: Q

    @property
    def center(self):
        return (self.lo + self.hi) / 2

    def __add__(self, other):
        return Box(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self, other):
        return Box(self.lo - other.hi, self.hi - other.lo)

    def __str__(self):
        return f'[{float(self.lo):g},{float(self.hi):g}]'


def read_mark(s):
    x = Q(s)
    half = Q(1, 2 * 10 ** len(s.partition('.')[2]))
    return Box(x - half, x + half)


def verify_readings(path):
    """Round-trip public records through the second reader's two original layouts."""
    raw = path.read_text(encoding='utf-8-sig')
    assert hashlib.sha256(raw.encode()).hexdigest() == PUBLIC_SHA
    data = {}
    for row in list(csv.reader(raw.splitlines()))[1:]:
        key = tuple(row[:5])
        assert key not in data and len(row) == 9
        data[key] = row[5:]
    assert len(data) == 146
    for extra in (False, True):
        if extra:
            order = ((n, p) for p, n in product(('OP', 'LA30'), '12'))
            suffix = 'response_ms,response_uV'
        else:
            order = product('12', PANELS)
            suffix = 'b_ms,b_uV'
        lines = ['subject,side,week,condition,a_ms,a_uV,' + suffix]
        for n, p in order:
            for w, s in product(('0', '10'), 'RL'):
                labels = ['summary', '1', '2']
                if (n, s, p) == ('1', 'L', 'DA0.01'):
                    labels.append('3')
                rows = [data.pop((n, s, w, p, tag)) for tag in labels]
                vals = ['|'.join(xs) if any(xs) else '' for xs in zip(*rows)]
                lines.append(','.join([n, s, w, p] + vals))
                if not extra:
                    yield n + s, p, int(w), vals
        digest = hashlib.sha256(('\n'.join(lines) + '\n').encode()).hexdigest()
        assert digest == (EXTRA_SHA if extra else READ_SHA)
    assert not data


def marks(path):
    records = {}
    for eye, panel, week, row in verify_readings(path):
        key = eye, panel, week
        assert key not in records
        n = 3 if (eye, panel) == ('1L', 'DA0.01') else 2
        record = {}
        for field, cell in zip(FIELDS, row):
            if panel == 'DA0.01' and field.startswith('a_'):
                assert not cell
                continue
            vals = list(map(read_mark, cell.split('|')))
            assert len(vals) == n + 1
            assert all(x.hi < 0 if field == 'a_uV' else x.lo > 0 for x in vals)
            # Displayed summary and arithmetic mean need only have overlapping
            # last-place intervals. The raw instrument inputs are unavailable.
            assert n * vals[0].lo <= sum(x.hi for x in vals[1:])
            assert n * vals[0].hi >= sum(x.lo for x in vals[1:])
            record[field] = vals
        if panel != 'DA0.01':
            record['P'] = [a + b for a, b in zip(record['a_uV'], record['b_uV'])]
            assert all(p.lo > 0 for p in record['P'])
        records[key] = record
    assert set(records) == set(product(EYES, PANELS, (0, 10)))
    return records


def hull(xs):
    xs = list(xs)
    return Box(min(x.lo for x in xs), max(x.hi for x in xs))


def choices(xs, mode):
    # A summary never counts as an extra repeat.
    if mode == 'summary':
        xs = xs[:1]
    else:
        xs = xs[1:]
    return xs if mode == 'stress' else [Box(x.center, x.center) for x in xs]


def deltas(records, mode):
    result = {}
    for eye, panel in product(EYES, PANELS):
        pre, post = (records[eye, panel, t] for t in (0, 10))
        for k in pre:
            result[eye, panel, k] = hull(y - x for x, y in product(
                choices(pre[k], mode), choices(post[k], mode)))
    return result


def h_box(records, eye, panel):
    x, y = (hull(choices(records[eye, panel, t]['P'], 'stress')) for t in (0, 10))
    return Box(x.lo / y.hi, x.hi / y.lo)


def need(pairs):
    """Smallest extra uniform error on each P permitting one shared inverse gain."""
    # For each (baseline x, followup y), set z=h/(1+h).
    # Every lower bound (x.lo-E)/(x.lo+y.hi) on z must fit under
    # every upper bound (u.hi+E)/(u.hi+v.lo), even across conditions.
    error = max((x.lo * v.lo - u.hi * y.hi) /
                (x.lo + y.hi + u.hi + v.lo)
                for (x, y), (u, v) in product(pairs, repeat=2))
    error = max(Q(0), error)
    low = max((x.lo - error) / (x.lo + y.hi) for x, y in pairs)
    high = min((x.hi + error) / (x.hi + y.lo) for x, y in pairs)
    assert low <= high and low < 1 and high > 0
    return error


def threshold(records, eye, panels, mode):
    cells = [choices(records[eye, panel, week]['P'], mode)
             for panel, week in product(panels, (0, 10))]
    return min(need(list(zip(p[::2], p[1::2]))) for p in product(*cells))


def run(path):
    records = marks(path)
    modes = ('summary', 'repeats', 'stress')
    summary, repeats, stress = [deltas(records, mode) for mode in modes]
    print('eye panel field | summary change | numbered repeats | repeats + half last place')
    counts = {}
    for key, box in stress.items():
        eye, panel, field = key
        print(*key, float(summary[key].center), repeats[key], box)
        if box.lo > 0 or box.hi < 0:
            counts[field] = counts.get(field, 0) + 1
        if field == 'b_uV':
            assert box.lo > 0 if eye[0] == '1' else box.hi < 0
        if panel == 'DA3' and field == 'b_ms':
            assert box.lo >= Q('1.8')
    assert counts['P'] == 10 and counts['a_uV'] == 10 and counts['b_uV'] == 16
    print('Strictly one direction after stress:', counts)
    print('L minus R of (DA minus LA3) change in each animal')
    for subject, panel, field in product(('1', '2'), ('DA3', 'DA10'), ('b_uV', 'P')):
        def side_contrast(data):
            left, right = [data[subject + s, panel, field] -
                           data[subject + s, 'LA3', field] for s in ('L', 'R')]
            return left - right
        result = [side_contrast(d) for d in (summary, repeats, stress)]
        print(subject, panel, field, *result)
        assert result[-1].hi < 0
    print('Inverse gain HULLS on stressed repeats. Additional P error in uV')
    for eye in EYES:
        d, l = [h_box(records, eye, panel) for panel in ('DA10', 'LA3')]
        print(eye, 'DA10', d, 'LA3', l)
        assert d.hi < l.lo or l.hi < d.lo
        bounds = []
        for panels in (('DA3', 'DA10'), ('DA10', 'LA3'), PEAKS):
            values = [threshold(records, eye, panels, mode) for mode in modes]
            print(eye, '+'.join(panels), *(f'{float(e):.8f}' for e in values),
                  f'(stress exact {values[-1]})')
            assert 0 <= values[-1] <= values[1]
            bounds.append(values)
        assert bounds[1] == bounds[2] and bounds[2][-1] > 0


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O. The audit uses assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf', type=Path, help='Optionally verify source PDF SHA-256')
    parser.add_argument('--records', type=Path, default=Path(__file__).with_name('records.csv'))
    args = parser.parse_args()
    if args.pdf:
        assert hashlib.sha256(args.pdf.read_bytes()).hexdigest() == SOURCE_SHA
    run(args.records)
