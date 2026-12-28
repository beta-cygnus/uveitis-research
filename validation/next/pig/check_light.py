"""Check archived OD amplitudes, side-specific tissue joins and matched DA alternatives.

All ratios use positive b-wave marker distances as printed. The fit columns
are verified as joins to fits.csv. See check.py for the separate shape proof.
No inference about optical input from step substitution is made here.
"""
import argparse
import csv
from datetime import date
from fractions import Fraction as F
from itertools import product
from pathlib import Path

LIMIT = F(4, 5)
TISSUE = {'B416': (2, 2), 'B417': (0, 0), 'B426': (0, 0)}
PROFILES = ('printed', 'no_reversal', 'resolved')
FLAGS = ('fixed_flag', 'alternative_flag', 'added_flag', 'lost_flag', 'later_vs_later_flag')


def require(ok, what):
    if not ok:
        raise ValueError(what)


def read(folder, filename, *cols):
    with (folder/filename).open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    keyed = {tuple(r[c] for c in cols): r for r in rows}
    require(len(keyed) == len(rows) and all(None not in r for r in rows), filename)
    return keyed


def verify(row, values):
    for name, value in values.items():
        got = row.pop(name)
        require(got == '' if value is None else F(got) == value, name)


def compare(table, key, **fields):
    row = table.pop(tuple(map(str, key)))
    verify(row, fields)


def percent(ratio):
    return round(100*(ratio-1), 3)


def sources(folder):
    keys = 'animal eye visit adapt step'.split()
    records = read(folder, 'printed.csv', *keys)
    points = read(folder, 'audit/markers.csv', *keys)
    tissue = read(folder, 'histology.csv', 'animal', 'eye')
    require(len(tissue) == 9 and len(records) == 288 and records.keys() == points.keys(), 'source size')
    od = {animal: (int(r['atrophy']), int(r['retina_cells']))
          for (animal, side), r in tissue.items() if side == 'OD'}
    require(od == TISSUE and all(r['detachment'] == '4' for r in tissue.values()), 'tissue key')
    animals = sorted({a for a, *_ in records})
    require(len(animals) == 12 and od.keys() <= set(animals), 'cohort')
    changes = read(folder, 'changes.csv', 'animal', 'eye', 'measure')
    raw, paired = {}, {}
    for a in animals:
        for step in range(1, 9):
            tag, seq, label = ('DA', step, 'Single') if step <= 6 else (
                'LA', step-6, 'Single 1Hz' if step == 7 else 'Cont.30Hz')
            name = f'DA{step}' if step <= 6 else ('LA_single' if step == 7 else 'LA_30')
            endpoints, days, grade = [], [], 0
            for visit in ('base', 'later'):
                key = (a, 'OD', visit, tag, str(seq))
                r, marker = records[key], points[key]
                value = F(r['b_uv'])
                require(value > 0 and r['label'] == label, 'step or magnitude')
                days.append(date.fromisoformat(r['day']))
                endpoints.append(value)
                # Code 2 denotes review, 1 includes a small marker separation.
                gap = int(marker['ay'])-max(int(marker['by']), int(marker['ny']))
                flag = 2 if F(r['b_ms']) <= F(r['a_ms']) or gap < -2 else int(gap <= 2)
                grade = max(grade, flag)
                raw[a, visit, step] = value, flag
            require((days[1]-days[0]).days in (53, 54), 'dates')
            start, end = endpoints
            paired[a, step] = end/start, grade
            atrophy, cells = od.get(a, (None, None))
            compare(changes, (a, 'OD', name), first_uv=start, later_uv=end,
                    pct=percent(end/start), drop20=end/start <= LIMIT,
                    timing_or_reversal=grade == 2, review_or_small=grade > 0,
                    terminal_atrophy=atrophy, terminal_retina_cells=cells)
    require(not changes, 'extra change')
    for a, levels in [('B416', {1}), ('B417', set()), ('B426', {1, 7, 8})]:
        require({i for i in range(1, 9) if paired[a, i][0] <= LIMIT} == levels, 'linked flags')
        require([paired[a, i][1] for i in range(1, 9)] == [1]+[0]*7, 'linked quality')
        for time in ['base', 'later']:
            m = points[a, 'OD', time, 'DA', '1']
            require(int(m['ay'])-int(m['by']) > 2, 'linked b separation')
        print(a, 'OD, terminal grades', od[a], 'DA1..6, single, 30 Hz:',
              *(str(float(percent(paired[a, i][0]))) for i in range(1, 9)))
    return animals, raw, paired


def audit_animals(folder, animals, raw, paired):
    animal = read(folder, 'animal.csv', 'animal', 'first_step')
    fits = read(folder, 'fits.csv', 'animal', 'first_step', 'shift', 'gain')
    eligible = {}
    for begin, a in product((1, 2, 3), animals):
        indices = range(begin, 7)
        values, codes = zip(*(paired[a, i] for i in indices))
        grade = max(codes)
        eligible[begin, a] = grade

        def falls(visit):
            return any(raw[a, visit, i][0]/raw[a, visit, i-1][0] <= LIMIT
                       for i in range(begin+1, 7))

        signs = {v > 1 for v in values if v != 1}
        low, high = any(v <= LIMIT for v in values), any(v >= 2-LIMIT for v in values)
        result = dict(review=grade == 2, review_or_small=grade > 0, opposite=len(signs) == 2,
                      any_drop20=low, any_rise20=high, both20=low and high,
                      base_brighter_drop20=falls('base'), later_brighter_drop20=falls('later'))
        for q, g in product(['fixed', 'brighter', 'dimmer', 'either'], ['fixed', 'free']):
            r = fits.pop((a, str(begin), q, g))
            label = F(r['min_pct']) <= 10
            require(F(r['min_pct']) != 10 and int(r['fit10']) == label, 'fit10 threshold')
            result[q+'_'+g] = label
        compare(animal, (a, begin), **result)
    require(not animal and not fits, 'profile roster')
    return eligible


def eyes(rows):
    return {a for a, _ in rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pig', type=Path, default=Path(__file__).resolve().parent)
    folder = cli.parse_args().pig
    animals, raw, paired = sources(folder)
    eligible = audit_animals(folder, animals, raw, paired)
    shifted = read(folder, 'shifted.csv', 'animal', 'from_step', 'to_step')
    screens = read(folder, 'screens.csv', 'first_step', 'screen', 'direction')
    events = {}
    for a, k in product(animals, range(1, 6)):
        for i, j in [(k, k+1), (k+1, k)]:
            x, f = raw[a, 'base', i]
            y, g = raw[a, 'later', i]
            z, h = raw[a, 'later', j]
            grade = max(f, g, h)
            triggered = dict(fixed_flag=y/x <= LIMIT, alternative_flag=z/x <= LIMIT,
                             later_vs_later_flag=z/y <= LIMIT)
            if triggered['fixed_flag'] != triggered['alternative_flag']:
                triggered['added_flag'] = z < y
                triggered['lost_flag'] = z > y
            else:
                triggered['added_flag'] = triggered['lost_flag'] = False
            events[a, i, j-i] = {k for k in triggered if triggered[k]}
            compare(shifted, (a, i, j), fixed_pct=percent(y/x), alternative_pct=percent(z/x),
                    within_later_pct=percent(z/y), timing_or_reversal=grade == 2,
                    review_or_small=grade > 0, **triggered)
    require(not shifted and len(events) == 120, 'substitution roster')

    def positives(group, steps, d, criterion='alternative_flag'):
        return {(a, i) for a, i in product(group, steps) if criterion in events[a, i, d]}

    def common(group, steps):
        low = positives(group, steps, -1)
        fixed = positives(group, steps, 1, 'fixed_flag')
        high = positives(group, steps, 1)
        require(fixed == positives(group, steps, -1, 'fixed_flag'), 'changed controls')
        counts = tuple(len(v) for v in (low, fixed, high))
        unique = tuple(len(eyes(v)) for v in (low, fixed, high))
        fresh = tuple(len(eyes(v)-eyes(fixed)) for v in (low, high))
        return counts, unique, fresh

    for begin, screen in product([1, 2, 3], PROFILES):
        group = {a for a in animals if eligible[begin, a] <= 2-PROFILES.index(screen)}
        for direction, d in [('brighter', 1), ('dimmer', -1)]:
            starts = [i for i in range(begin, 7) if begin <= i+d <= 6]
            result = dict(animals=len(group), comparisons=len(group)*len(starts))
            for name in FLAGS:
                found = positives(group, starts, d, name)
                result[name+'_n'] = len(found)
                result[name+'_eyes'] = len(eyes(found))
            compare(screens, (begin, screen, direction), **result)
            if (begin, screen, d) == (1, 'printed', 1):
                before = eyes(positives(group, starts, d, 'fixed_flag'))
                after = eyes(positives(group, starts, d))
                require(result['added_flag_eyes'] == 3 and not after-before, 'eye vs row')
        # Use identical animal and starting-step opportunities in both directions.
        starts = list(range(begin+1, 6))
        matched = common(group, starts)
        print(begin, screen, 'OD', len(group), 'rows', len(group)*len(starts),
              'lower/fixed/higher (rows, eyes), new eyes lower/higher:', matched)
        if screen == 'resolved' and begin == 2:
            require(len(group) == 9 and matched == ((14, 4, 6), (9, 2, 4), (7, 2)), 'steps 2-6')
            require(common(group, [4, 5]) == ((5, 3, 6), (5, 2, 4), (3, 2)), 'same nine eyes')
            require(common(group, [3])[0][::2] == (9, 0), 'step 3')
        if screen == 'resolved' and begin == 3:
            require(len(group) == 11 and matched == ((6, 3, 6), (6, 2, 4), (4, 2)), 'steps 3-6')
            require([common(group, [i])[0][::2] for i in starts] == [(6, 4), (0, 2)],
                    'separate starts')
    require(not screens, 'screen roster')
    print('PASS 96 measured pairs, 120 substitutions, 36 profiles, 18 screens, 3 tissue joins')


if __name__ == '__main__':
    main()
