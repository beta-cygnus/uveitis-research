"""Replay eight published EAU table rows in Gutowski et al. (2017), CC BY 4.0.

See README.md for provenance and exclusions. No inference from image similarity.
"""
import argparse
import csv
import hashlib
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_SHA = 'a5781adfadbb846e06cbca84da506c8ddb2d2b98245ab0169a945468163e6194'


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read():
    data = {}
    with (HERE/'observations.csv').open(encoding='ascii') as f:
        records = csv.DictReader(f)
        check(records.fieldnames == 'animal side day oct_vitreous consolidation hist_vitreous hist_grade'.split(),
              'headers')
        for r in records:
            key = (r['animal'], r['side'], int(r['day']))
            check(key not in data and None not in r, 'repeated row or extra field')
            check(r['consolidation'] in ('absent', 'present'), 'indicator')
            v = None if r['oct_vitreous'] == 'slash_zero' else int(r['oct_vitreous'])
            hv, h = (Fraction(r[k]) if r[k] else None for k in ('hist_vitreous', 'hist_grade'))
            check((hv is None) == (h is None) == (key[2] == 15), 'terminal histology')
            data[key] = (v, r['consolidation'] == 'present', hv, h)
    roster = [('EAU'+str(i), 'R') for i in range(1, 5)]
    check(set(data) == {(*eye, day) for eye in roster for day in (15, 21)}, 'roster')
    return [(data[(*eye, 15)], data[(*eye, 21)]) for eye in roster]


def aggregate(rows, omit_consolidation, slash_as_zero):
    known = []
    problem = slash = 0
    for (a, early, _, _), (b, late, tissue, grade) in rows:
        if omit_consolidation and (early or late):
            problem += 1
            continue
        if (a is None or b is None) and not slash_as_zero:
            slash += 1
            continue
        x, y = (0 if v is None else v for v in (a, b))
        known.append((x, y, y-x, tissue, grade))
    rises, falls = (sum(k*delta > 0 for _, _, delta, _, _ in known) for k in (1, -1))
    stable = len(known)-rises-falls
    check(len(known)+problem+slash == 4, 'coverage')
    return (problem, slash, rises, stable, falls), known


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--table', type=Path, help='optional original NIH table JPEG for digest verification')
    args = cli.parse_args()
    if args.table:
        check(hashlib.sha256(args.table.read_bytes()).hexdigest() == SOURCE_SHA, 'table version')
    rows = read()
    # Columns: excluded for consolidation, ambiguous, rise, tie, fall.
    expected = {(False, False): (0, 2, 2, 0, 0), (True, False): (1, 2, 1, 0, 0),
                (False, True): (0, 0, 2, 2, 0), (True, True): (1, 0, 1, 2, 0)}
    for (omit, recode), counts in expected.items():
        got, _ = aggregate(rows, omit, recode)
        check(got == counts, 'sensitivity')
        print(f'omit_consolidation={omit} slash_as_zero={recode}', got)
    _, usable = aggregate(rows, False, False)
    first, second = sorted(usable, key=lambda p: p[-1], reverse=True)
    check(first == (38, 47, 9, 178, 1) and second == (4, 62, 58, 56, Fraction(1, 2)),
          'numeric comparison')
    check(aggregate(rows, True, False)[1] == [second], 'flagged eye')
    check(sorted(v[1][-2:] for v in rows if v[0][0] is None) == [(1, 0), (2, 0)],
          'ambiguous rows')
    check(first[0] > second[0] and first[1] < second[1] and first[2] < second[2],
          'ordering against endpoint grade')
    print('PASS 4 mice | 4 right eyes | 2 unambiguous numeric pairs | 1 without consolidation')


if __name__ == '__main__':
    main()
