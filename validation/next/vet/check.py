"""Audit Fischer et al. 2019 Table 2. CC BY 4.0. No individual data inferred."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import re
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
D = F(1, 2)  # nearest-day rounding allowance


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read():
    with (HERE/'followup.csv').open(encoding='ascii') as f:
        columns, *data = csv.reader(f)
    check(columns == 'minimum eyes controlled mean_days sd_days min_days max_days'.split(), 'columns')
    check([r[0] for r in data] == ['30d', '3mo', '5mo', '7mo', '1y'], 'cutoffs')
    return [tuple(map(int, r[1:])) for r in data]


def source(path, rows):
    t = ET.parse(path)
    check(t.findtext('.//article-id[@pub-id-type="pmcid"]') == 'PMC6335700', 'source')
    tr = t.findall('.//table-wrap[@id="Tab2"]//tr')[1:]
    check(len(tr) == len(rows), 'Table 2')
    for r, group in zip(rows, tr):
        cols = [' '.join(''.join(x.itertext()).split()) for x in group]
        nums = [list(map(int, re.findall('[0-9]+', y))) for y in cols]
        check(nums[0][1:3] == [r[0], 86] and nums[1][:2] == [r[1], r[0]], 'denominators')
        check(tuple(sum(nums[2:], [])) == r[2:], 'durations')
    print('Checked all Table 2 counts and durations in supplied XML')


def scenarios(rows):
    n, c = rows[0][:2]
    long, long_c = rows[2][:2]
    # Held-out (short) vs retained (long), each controlled vs other.
    slots = (c-long_c, n-long-(c-long_c), long_c, long-long_c)
    check(slots == (25, 0, 27, 7), '5-month split')
    for omission, final in product([False, True], repeat=2):
        counts = set()
        for a, b, u, v in product(*(range(min(m, 3)+1) for m in slots)):
            if a+b+u+v != 3:
                continue
            if omission and a+b != 1:
                continue
            if final and u < 1:
                continue
            counts.add(a+u)
        check(counts == set(range(int(omission)+int(final), 4)), 'possible joint counts')
        print(f'1 excluded at five months assumed={omission}, '
              f'Fig 3 final control assumed={final}: {min(counts)} to {max(counts)} of 3')


def audit(rows):
    # Necessary conditions if these are nested subsets of one fixed follow-up duration per eye.
    def total(index, pad):
        n, _, avg, *_ = rows[index]
        return n*(avg+pad)

    lower, upper = [(total(2, p)-total(3, -p))/(rows[2][0]-rows[3][0]) for p in (-D, D)]
    check(lower > rows[3][4] and (lower, upper) == (F('240.9'), F('246.7')), '5 vs 7 months')
    print('Omitted-duration mean under nesting, 5 vs 7 months:',
          float(lower), 'to', float(upper), 'days')

    def squares(index, pad, correction):
        n, _, avg, sd, *_ = rows[index]
        return n*(avg+pad)**2+(n-correction)*(sd+pad)**2

    for label, correction, expected in [('sample', 1, -17242), ('population', 0, -11402)]:
        maximum = squares(0, D, correction)-squares(1, -D, correction)
        check(maximum == expected < 0, '30 days vs 3 months')
        print(f'Maximum difference in summed squared durations, 30 days vs 3 months, {label} SD:',
              maximum, 'days squared')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--xml', type=Path, help='optional local Europe PMC fullTextXML')
    args = cli.parse_args()
    rows = read()
    if args.xml:
        source(args.xml, rows)
    scenarios(rows)
    audit(rows)
    print('PASS arithmetic and conditional bounds. Duration summaries conflict under nesting.')
