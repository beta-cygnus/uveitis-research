"""Aggregate audit of the Kiel eye-labelled behavioral data. No row export."""
import argparse
import hashlib
import re
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as Q
from pathlib import Path

PDF = '085d587d6539d50009c1cc40d042ba3dd0d1c1245ddc9ecbe527355164202d6c'
READING = 'edcd49aa45d16c4bbf0b3efa6acebdafbdac1f443afbf2f870a2f3babf824a57'
# Bounds in thousandths of a cycle per degree. Each row gives the full
# estimate followed by the envelope over four whole-animal omissions.
EXPECTED = {
    (3, 'all'): (65, 126, Q(41, 2), Q(1099, 6)),
    (3, 'fall'): (Q(641, 6), Q(1129, 6), 61, Q(1007, 4)),
    (3, 'other'): (Q(31, 2), Q(153, 2), Q(-213, 4), Q(275, 2)),
    (3, 'gap'): (Q(91, 3), Q(518, 3), Q(-92, 3), Q(427, 2)),
    (2, 'all'): (Q(-1559, 8), Q(-1437, 8), Q(-479, 2), Q(-255, 2)),
    (2, 'fall'): (Q(-469, 2), Q(-1285, 6), Q(-581, 2), Q(-613, 4)),
    (2, 'other'): (-224, Q(-611, 3), Q(-611, 2), Q(-275, 2)),
    (2, 'gap'): (Q(-185, 6), Q(59, 6), Q(-521, 6), Q(274, 3)),
}


def extract(path):
    import pypdf
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PDF
    doc = pypdf.PdfReader(path)
    lines = ['id,animal,eye,time,group,acuity,contrast,score,gs,gc,ga']
    eyes = defaultdict(dict)
    for page in doc.pages[77:82]:
        for line in page.extract_text().splitlines():
            if not re.match(r'^\d+\s+\d+\s+[01]\s+[0-4]\s+[01]\s+', line.strip()):
                continue
            fields = line.replace(',', '.').split()
            if len(fields) == 10:
                fields.insert(-1, '')  # contrast group left blank if untested
            assert len(fields) == 11
            lines.append(','.join(fields))
            _, mouse, side, t, group = map(int, fields[:5])
            acuity, contrast, grade = map(Decimal, fields[5:8])
            assert fields[8] == str(int(grade > 0) + int(grade >= 2))
            assert fields[9] == ('' if contrast == 777 else str(int(contrast > Decimal('3.42'))))
            assert fields[10] == str(int(acuity >= Decimal('0.428')))
            assert t not in eyes[mouse, side]
            eyes[mouse, side][t] = (group, grade, int(acuity*1000), contrast)
    assert hashlib.sha256(('\n'.join(lines) + '\n').encode()).hexdigest() == READING
    assert len(lines) == 148 and len(eyes) == 39
    return eyes


def observed(c):
    return c not in (777, 999)


def source_checks(eyes):
    visits = defaultdict(list)
    for (m, side), records in eyes.items():
        for t, row in records.items():
            visits[m, t].append(row)
    sides = [(a, b) for pair in visits.values() if len(pair) == 2 for a, b in [pair]]
    both = [(a, b) for a, b in sides if observed(a[3]) and observed(b[3])]
    assert (len(sides), sum(a[2] != b[2] for a, b in sides)) == (71, 40)
    assert (len(both), sum(a[3] != b[3] for a, b in both)) == (57, 17)
    eau = {eye: v for eye, v in eyes.items() if v[0][0] == 1}
    assert all(set(v) == set(range(max(v)+1)) and all(x[0] == 1 for x in v.values())
               for v in eau.values())
    for t, n, k in zip(range(5), (32, 32, 24, 16, 8), (28, 30, 22, 2, 6)):
        rows = [v[t] for v in eau.values() if t in v]
        assert len(rows) == n and sum(observed(x[3]) for x in rows) == k
    missing = [r[2] for v in eau.values() for r in v.values() if r[3] == 999]
    assert len(missing) == 18 and missing.count(0) == 17
    return {k: r for k, r in eau.items() if 4 in r}


def mean(xs):
    return sum(xs, Q(0)) / len(xs)


def avg_bounds(sample, ref):
    # A zero is a censored reading, represented by the closure [0,61].
    grouped = defaultdict(list)
    for (mouse, side), data in sample.items():
        a, b = data[ref][2], data[4][2]
        grouped[mouse].append((b-(a or 61), (b or 61)-a))
    return tuple(mean([mean([pair[j] for pair in pairs]) for pairs in grouped.values()])
                 for j in (0, 1))


def compare(sample, ref):
    out = {'all': avg_bounds(sample, ref)}
    for label, flag in [('fall', True), ('other', False)]:
        sub = {k: r for k, r in sample.items() if (r[4][1] < r[3][1]) == flag}
        out[label] = avg_bounds(sub, ref)
    x, y = out['fall'], out['other']
    out['gap'] = (x[0]-y[1], x[1]-y[0])
    return out


def check(data):
    mice = {m for m, s in data}
    assert len(data) == 8 and len(mice) == 4
    assert all(r[4][2] < r[2][2] for r in data.values())
    assert max(r[4][2] for r in data.values()) == 397
    for ref in (3, 2):
        whole = compare(data, ref)
        deletes = [compare({k: v for k, v in data.items() if k[0] != m}, ref) for m in mice]
        for name, band in whole.items():
            envelope = min(x[name][0] for x in deletes), max(x[name][1] for x in deletes)
            assert band + envelope == EXPECTED[ref, name]
        if ref == 3:
            assert sum(x['gap'][0] <= 0 <= x['gap'][1] for x in deletes) == 2
        else:
            assert sum(x['gap'][1] < 0 for x in deletes) == 3
            assert sum(x['gap'][0] > 0 for x in deletes) == 1
        status = Counter()
        for r in data.values():
            prior, later = r[ref][3], r[4][3]
            if observed(prior) and observed(later):
                status[r[4][1] < r[3][1], (later > prior)-(later < prior)] += 1
        assert status == ({(False, -1): 1, (False, 0): 1} if ref == 3 else
                          {(True, 1): 3, (False, 1): 2, (False, 0): 1})
    changes = Counter()
    for r in data.values():
        a, b = r[3][2], r[4][2]
        changes[r[4][1] < r[3][1], None if a == b == 0 else (b > a)-(b < a)] += 1
    assert changes == {(True, 1): 3, (True, None): 1, (False, None): 1,
                       (False, 1): 1, (False, -1): 1, (False, 0): 1}
    print('Source digest, all 147 records and late paired checks passed.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O. This audit uses assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf', type=Path)
    args = parser.parse_args()
    if args.pdf:
        check(source_checks(extract(args.pdf)))
    else:
        print('Frozen aggregates only. Use --pdf to recompute from the source.')
    print('Change to day 18, cpd. Full lower/upper, then deletion envelope.')
    for (date, label), bounds in EXPECTED.items():
        print({2: 10, 3: 13}[date], label, *(f'{float(v)/1000:+.6f}' for v in bounds))
