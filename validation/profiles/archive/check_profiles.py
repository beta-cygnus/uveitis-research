"""Summarize existing animal ERG profiles at the two visits of one local archive."""
from argparse import ArgumentParser
from fractions import Fraction as F
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / 'window')]
from profile_bounds import prepare
import report

HEADER = 'study,animal,eye,day,trace,endpoint,strength_cd_s_m2,amplitude_uv,quality'
UNTESTED = ('mismatch', 'quality', 'zero', 'missing')
TESTED = ('order_failed', 'no_scale', 'other_scale_only', 'fixed_possible')
DIRECTIONS = ('all_below_one', 'all_above_one', 'both_directions')
check = report.check


def decimal(text):
    check(isinstance(text, str) and report.AMPLITUDE.fullmatch(text), 'Invalid decimal.')
    return F(text)


def read_profiles(path, study, roster, tables, days, grid):
    check(path.is_file() and not path.is_symlink(), 'Supply an ordinary profiles CSV.')
    with path.open('rb') as source:
        raw = source.read(report.MAX_BYTES + 1)
    check(len(raw) <= report.MAX_BYTES, 'Profiles file too large.')
    raw = raw.replace(b'\r\n', b'\n')
    check(raw.isascii() and b'\r' not in raw, 'Use unquoted ASCII and LF or CRLF.')
    lines = raw.decode().removesuffix('\n').split('\n')
    check(lines[0] == HEADER and len(lines) <= 2*report.MAX_EYES+1,
          'Check profiles header and row limit.')
    traces = {r['trace']: slot for slot, r in tables['erg'].items()}
    rows = {}
    for line in lines[1:]:
        fields = line.split(',')
        check(len(fields) == 9, 'Wrong number of profile fields.')
        source, animal, side, day, trace, code, strength, amplitude, quality = fields
        slot = animal, side, day
        check(source == study and slot[:2] in roster and day in days, 'Profile outside roster or schedule.')
        check(report.TOKEN.fullmatch(trace) and report.TOKEN.fullmatch(code), 'Invalid profile code.')
        check(traces.setdefault(trace, slot) == slot, 'Trace reused across eye or visit slots.')
        check(quality in ('good', 'poor', 'unknown') and (amplitude or quality != 'good'),
              'Invalid profile quality or absent accepted value.')
        level = decimal(strength)
        key = slot, level
        check(level in grid and key not in rows, 'Extra or repeated strength for an eye and visit.')
        rows[key] = trace, code, decimal(amplitude) if amplitude else None, quality
    return rows


def outcome(key, tables, rows, days, grid, reference, endpoint, lo, hi, tol):
    problems = set()
    peaks = []
    for day in days:
        slot = key + (day,)
        anchor = tables['erg'].get(slot)
        if not anchor:
            problems.add('missing')
        else:
            if anchor['endpoint'] != endpoint:
                problems.add('mismatch')
            if anchor['quality'] != 'good' or anchor.get('recordability', 'measured') != 'measured':
                problems.add('quality')
            if anchor['amplitude_uv'] and not F(anchor['amplitude_uv']):
                problems.add('zero')
        visit = []
        for level in grid:
            row = rows.get((slot, level))
            if row is None:
                problems.add('missing')
                continue
            trace, code, value, quality = row
            if code != endpoint or (anchor and anchor['trace'] != trace):
                problems.add('mismatch')
            if (level == reference and anchor and anchor['amplitude_uv'] and
                    value is not None and value != F(anchor['amplitude_uv'])):
                problems.add('mismatch')
            if quality != 'good':
                problems.add('quality')
            if value == 0:
                problems.add('zero')
            visit.append(value)
        peaks.append(visit)
    if problems:
        return next(p for p in UNTESTED if p in problems), None
    model = prepare(grid, *peaks, lo, hi)
    if model.order_error() > tol:
        return 'order_failed', None
    intervals = model.intervals(tol)
    if not intervals:
        return 'no_scale', None
    if any(a <= 1 and (b is None or 1 <= b) for a, b in intervals):
        return 'fixed_possible', None
    # Use the actual union. A gap can exclude one while allowing either side.
    if all(b is not None and b < 1 for _, b in intervals):
        return 'other_scale_only', 'all_below_one'
    if all(a > 1 for a, _ in intervals):
        return 'other_scale_only', 'all_above_one'
    return 'other_scale_only', 'both_directions'


def count(eyes):
    return [len(eyes), len({key[0] for key in eyes})]


def summarize(selected, rows, days, labels, grid):
    def statuses(day, level):
        missing, zero = [], []
        for key in selected:
            row = rows.get((key+(day,), level))
            if row is None or row[2] is None:
                missing.append(key)
            elif row[2] == 0:
                zero.append(key)
        return dict(missing=count(missing), zero=count(zero))

    def cases(categories):
        return count([key for key, (state, _) in selected.items() if state in categories])

    result = dict(roster=count(selected), tested=cases(TESTED), untested=cases(UNTESTED),
                  untested_reasons={p: cases((p,)) for p in UNTESTED})
    result.update({p: cases((p,)) for p in TESTED})
    result['other_scale_directions'] = {
        d: count([key for key, (_, direction) in selected.items() if direction == d])
        for d in DIRECTIONS}
    result['level_status'] = [dict(strength_cd_s_m2=label, earlier=statuses(days[0], level),
                                   later=statuses(days[1], level)) for label, level in zip(labels, grid)]
    return result


def evaluate(folder, profiles, *, days, endpoint, strengths, reference, qmin, qmax,
             error, v_drop=1, s_rise=1):
    check(isinstance(days, (list, tuple)) and all(isinstance(d, str) for d in days),
          'Specify two days.')
    check(isinstance(endpoint, str) and report.TOKEN.fullmatch(endpoint) and endpoint != 'NONE',
          'Specify an ERG endpoint.')
    check(all(type(v) is int and 1 <= v <= 4 for v in (v_drop, s_rise)), 'Invalid grade change.')
    check(isinstance(strengths, (list, tuple)) and 2 <= len(strengths) <= 16,
          'Supply 2 to 16 strengths.')
    grid = tuple(map(decimal, strengths))
    ref, lo, hi, tol = map(decimal, (reference, qmin, qmax, error))
    check(0 < lo <= hi and 0 <= tol < 1, 'Invalid input range or error fraction.')
    check(grid[0] > 0 and all(a < b for a, b in zip(grid, grid[1:])) and ref in grid,
          'Require increasing positive strengths including the reference.')
    folder = Path(folder)
    roster, tables = report.load(folder, days)
    study = next(report.read(folder, 'roster'))[1]['study']
    rows = read_profiles(Path(profiles), study, roster, tables, days, grid)
    everyone, subgroup = {}, {}
    for key in roster:
        # Only V and masked corroboration determine membership. No ERG drop
        # criterion is used. The window function still needs its pct argument.
        r = report.classify(key, days, tables, v_drop, s_rise, 20, endpoint)
        state = outcome(key, tables, rows, days, grid, ref, endpoint, lo, hi, tol)
        everyone[key] = state
        if r['v'] == 'fall' and r['corroborated'] is True:
            subgroup[key] = state
    rules = dict(v_drop=v_drop, s_rise=s_rise, reference_cd_s_m2=reference,
                 qmin=qmin, qmax=qmax, error=error)
    return dict(schema='archive-profiles-v1', rules=rules,
                all=summarize(everyone, rows, days, strengths, grid),
                corroborated_fall=summarize(subgroup, rows, days, strengths, grid))


class Parser(ArgumentParser):
    def error(self, message):
        self.exit(2, 'Invalid arguments. See --help.\n')


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument('folder', help='Existing two-visit archive folder')
    parser.add_argument('profiles', help='Separate profile CSV')
    parser.add_argument('--days', required=True, help='Two consecutive scheduled days, comma-separated')
    parser.add_argument('--endpoint', required=True, help='Window reference endpoint code')
    parser.add_argument('--strengths', required=True, help='Increasing linear cd s/m2, comma-separated')
    parser.add_argument('--reference', required=True, help='Strength of the window endpoint')
    parser.add_argument('--qmin', required=True)
    parser.add_argument('--qmax', required=True)
    parser.add_argument('--error', required=True, help='Fraction in [0,1)')
    parser.add_argument('--v-drop', type=int, default=1)
    parser.add_argument('--s-rise', type=int, default=1)
    args = vars(parser.parse_args())
    for key in ('days', 'strengths'):
        args[key] = args[key].split(',')
    try:
        result = evaluate(**args)
    except report.Problem as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError:
        print('Cannot read the local files.', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
