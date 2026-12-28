"""Run the actual archive reports on a temporary fictional enumeration.

The 4096 slots index combinations of dice, not sampled observations. One
invented record per slot. No temporary rows or source identifiers are shared.
"""
from collections import Counter
from contextlib import ExitStack
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from simulate import states, totals, signals, THREE
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'window'), str(ROOT / 'validation/profiles/archive')]
import report
import check_profiles as batch

DAYS = ['7', '14']
ENDPOINT = 'DARK_B'
GRID = ['0.1', '1', '10']


def number(v):
    label = str(float(v)).removesuffix('.0')
    assert F(label) == v
    return label


def create(folder):
    files = dict(report.SPEC)
    files['erg'] += ',recordability'
    files['profiles'] = batch.HEADER
    excluded = Counter()
    with ExitStack() as stack:
        streams = {k: stack.enter_context((folder/(k+'.csv')).open('w', encoding='ascii', newline='\n'))
                   for k in files}

        def add(k, *fields):
            print(*fields, sep=',', file=streams[k])

        for key, header in files.items():
            add(key, header)
        for i, (hidden, loss, a, b, passed, accepted) in enumerate(states()):
            subject = f'SIM,A{i},R'
            add('roster', subject)
            x, y = signals(F(2), THREE if loss else F(1))
            for j, day in enumerate(DAYS):
                scan, trace = f'S{i}_{j}', f'T{i}_{j}'
                add('scores', subject, day, scan, 3-j, 2-j, 1, 1, 1+j)
                # "clear" for a hidden early lesion is an intentional false pass.
                region = 'full'
                impaired = not passed and not j
                add('views', subject, day, scan, region, 'partial' if impaired else 'clear',
                    'unknown' if impaired else 'none', 'yes', 1+j*a, 1+j*b)
                peaks = (x, y)[j]
                if j and not accepted:
                    # Illustrate four causes of non-qualification. The cycle has
                    # no biological meaning and never creates a measured zero.
                    reason = ('absent', 'poor', 'nonrecordable', 'endpoint')[sum(excluded.values()) % 4]
                    excluded[reason] += 1
                    if reason == 'absent':
                        continue
                    add('erg', subject, day, trace, 'OTHER' if reason == 'endpoint' else ENDPOINT,
                        '' if reason == 'nonrecordable' else number(peaks[1]),
                        'poor' if reason == 'poor' else 'good',
                        'nonrecordable' if reason == 'nonrecordable' else 'measured')
                    continue
                add('erg', subject, day, trace, ENDPOINT, number(peaks[1]), 'good', 'measured')
                for level, amplitude in zip(GRID, peaks, strict=True):
                    add('profiles', subject, day, trace, ENDPOINT, level, number(amplitude), 'good')
    assert set(excluded.values()) == {384} and len(excluded) == 4


def both(n):
    # One eye per invented unit only.
    return [n, n]


def run():
    c = totals()
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        create(folder)
        out = report.report(folder, DAYS, ENDPOINT, 1, 1, 20)
        fixed = out['fundus']['stable']
        for key, k in [('roster', 'base'), ('recorded_rise', 'base'), ('clear_pairs', 'field'),
                       ('corroborated', 'selected'), ('also_v_fall', 'selected'),
                       ('qualified_on_v', 'tested')]:
            assert fixed[key] == both(c[k]), (key, fixed[key])
        assert fixed['all_three'] == both(0)
        print('Matched two-date report', {k: fixed[k][0] for k in
              ('roster', 'clear_pairs', 'corroborated', 'qualified_on_v', 'all_three')})
        for lo, category in [('0.5', 'both_directions'), ('1', 'all_below_one')]:
            full = batch.evaluate(folder, folder/'profiles.csv', days=DAYS, endpoint=ENDPOINT,
                                  strengths=GRID, reference='1', qmin=lo, qmax='2', error='0.05')
            assert full['all']['roster'] == both(c['base'])
            assert full['all']['tested'] == both(c['qualified'])
            assert full['all']['other_scale_only'] == both(1024)
            assert full['all']['fixed_possible'] == both(1536)
            scope = full['corroborated_fall']
            assert scope['roster'] == both(c['selected'])
            assert scope['tested'] == both(c['tested'])
            assert scope['untested'] == both(c['selected']-c['tested'])
            assert scope['fixed_possible'] == both(c['tested']-c['tested_loss'])
            assert scope['order_failed'] == scope['no_scale'] == both(0)
            assert scope['other_scale_only'] == both(c['tested_loss'])
            assert scope['other_scale_directions'][category] == both(c['tested_loss'])
            print('Min q', lo, 'tested', scope['tested'][0], category, scope['other_scale_only'][0])
    print('PASS fictional visibility, reader, ERG and input-direction checks')


if __name__ == '__main__':
    run()
