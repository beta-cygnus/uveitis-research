"""Independent Orlans DA10 and structural matching checks. Standard library only."""
import argparse
import hashlib
import re
import zipfile
from decimal import Decimal as D
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

BOOK = '706ba38bbd23d55123aa237baaa0d1280a01e5362c5c19e01f80958312863dfc'
CAPTIONS = 'ce46ed379b6e2e31ecd047a68d16964c88e7564cb86b1bf7317792b9180c2493'
OCT = {'printed': (16, 17, 14, 17), 'guarded': (14, 16, 9, 17)}
ERG = {'keys': (14, 15, 15, 16), 'completion': (15, 16, 16, 17),
       'ignore keys': (9, 13, 11, 15)}


def col_number(s):
    n = 0
    for c in s:
        n = 26*n + ord(c) - ord('A') + 1
    return n


def sheets(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == BOOK
    tables = {}
    with zipfile.ZipFile(path) as z:
        names = ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')
        rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        refs = {x.get('Id'): x.get('Target') for x in rels}
        strings = [''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for x in names:
            name = x.get('name')
            if not re.fullmatch(r'Fig (6a|S3[abgdh]|S4[a-f])', name):
                continue
            uri = refs[x.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')]
            root = ET.fromstring(z.read('xl/' + uri))
            t = {}
            for cell in root.findall('.//{*}c'):
                v = cell.findtext('{*}v')
                if v is None:
                    continue
                letters, n = re.fullmatch(r'([A-Z]+)([0-9]+)', cell.get('r')).groups()
                t[col_number(letters), int(n)] = strings[int(v)] if cell.get('t') == 's' else D(v)
            assert t[1, 1] == name
            tables[name[4:]] = t
    return tables


def waves(t, side):
    assert t[2, 11] == 1 and t[3, 1] == 'a wave' and t[37, 1] == 'b wave'
    start = 3 + side*17
    expected = ('Injected', 'Uninjected')[side]
    assert t[start, 2] == t[start+34, 2] == expected
    out = {}
    for i in range(start, start+17):
        key = t.get((i, 3))
        assert key == t.get((i+34, 3)) and key not in out
        a, b = t.get((i, 11)), t.get((i+34, 11))
        assert (a is None) == (b is None)
        if a is not None:
            assert b > a > 0
        out[key] = None if a is None else (b, b-a)
    return out


def falls(x, y):
    return x is not None and y is not None and all(post < pre for pre, post in zip(x, y))


def minimum(x, y):
    """Maximize the number of pairs that can avoid a strict fall in every component."""
    assert len(x) == len(y) == 17
    paired = {}

    def add(i, reached):
        for j, later in enumerate(y):
            if j in reached or falls(x[i], later):
                continue
            reached.add(j)
            if j not in paired or add(paired[j], reached):
                paired[j] = i
                return True
        return False

    return 17 - sum(add(i, set()) for i in range(17))


def matrix(t, side):
    start = 3 + side*17
    assert t[start, 2] == ('Injected', 'Uninjected')[side]
    return [[t[c, r] for r in range(3, 11)] for c in range(start, start+17)]


def oct_bounds(before, after, mask, radius):
    def transform(values, sign):
        if mask and 0 in values:
            return None
        return (sum(values)/8 + sign*radius,)
    return minimum([transform(a, -1) for a in before], [transform(a, 1) for a in after])


def verify(path):
    t = sheets(path)
    labels = []
    for block in ('ace', 'bdf'):
        sets = [{t['S4'+letter][c, 3] for c in range(3, 20)
                 if (c, 3) in t['S4'+letter]} for letter in block]
        assert len(sets[-1]) == 17 and set.union(*sets) == sets[-1]
        labels.append(sets[-1])
    assert not labels[0].intersection(labels[1])
    for pos, (cohort, side) in enumerate(product('AB', range(2))):
        s4, s3 = ('ac', 'ag') if cohort == 'A' else ('bd', 'bh')
        x, y = [waves(t['S4'+c], side) for c in s4]
        keyed = {k for k in x.keys() & y.keys() if k is not None and x[k] and y[k]}
        assert len(keyed) == (15 if cohort == 'A' else 16)
        n = sum(falls(x[k], y[k]) for k in keyed)
        assert n == ERG['keys'][pos]
        assert all(falls(x[k], y[k]) or falls(y[k], x[k]) for k in keyed)
        # Only observed unmatched follow-ups can contribute.
        old = [v for k, v in x.items() if k not in keyed]
        new = [v for k, v in y.items() if k not in keyed and v is not None]
        assert len(new) == 1 and all(falls(u, new[0]) for u in old)
        assert n + len(new) == ERG['completion'][pos]
        assert minimum(list(x.values()), list(y.values())) == ERG['ignore keys'][pos]
        print(cohort + 'RL'[side], 'unmatched month 1 lower bounds, month 3',
              tuple(map(float, map(min, zip(*old)))), tuple(map(float, new[0])))
        p, q = [matrix(t['S3'+c], side) for c in s3]
        assert oct_bounds(p, q, False, 0) == OCT['printed'][pos]
        assert oct_bounds(p, q, True, D('.5')) == OCT['guarded'][pos]
    discrepancies = []
    # Month 2 is incomplete in S3d, so check only its otherwise informative
    # L-column example for numeric zeros. It never enters a trajectory.
    assert sum(t['S3d'][12, i] == 0 for i in range(3, 11)) == 2
    assert sum(t['S3d'][12, i] for i in range(3, 11))/8 == t['6a'][12, 4] == D('6.5')
    for r, name in [(3, 'S3a'), (5, 'S3g')]:
        for j in range(3, 37):
            avg = sum(t[name][j, i] for i in range(3, 11))/8
            if abs(avg - t['6a'][j, r]) > D('.00501'):
                discrepancies.append((j, r, avg))
    assert discrepancies == [(12, 5, D('5.25'))] and abs(t['6a'][12, 5] - D('9.88')) < D('.00001')
    for side in (0, 1):
        rows = [[(t['6a'][c, r],) for c in range(3+17*side, 20+17*side)] for r in (3, 5)]
        assert minimum(*rows) == OCT['printed'][side]


def report():
    for name, erg in ERG.items():
        for setting, oct_counts in OCT.items():
            eyes = [max(a+b-17, 0) for a, b in zip(erg, oct_counts)]
            arms = (eyes[:2], eyes[2:])
            one = sum(max(arm) for arm in arms)
            both = sum(max(sum(arm)-17, 0) for arm in arms)
            print(name, setting, 'eye strata', eyes, 'total', sum(eyes),
                  'animals with >=1 qualifying eye', one, 'with two', both)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O. The checks use assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--book', type=Path)
    parser.add_argument('--captions', type=Path)
    args = parser.parse_args()
    if args.captions:
        assert hashlib.sha256(args.captions.read_bytes()).hexdigest() == CAPTIONS
    if args.book:
        verify(args.book)
    report()
