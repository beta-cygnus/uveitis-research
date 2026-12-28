"""Exact bounds for scheduled same-eye archives with partial structural visibility."""
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'archive'))
import archive as a

NAMES = ('any_rise', 'retained_rise', 'with_erg_drop', 'retained_with_erg_drop')


def options(x, hidden, reader):
    if x.s is None:
        return (None,)
    extra = hidden if x.view == 'partial' else 0
    return range(max(0, x.s-reader), min(4, x.s+reader+extra)+1)


def optimize(visits, choices, use, threshold):
    """Triples hold minimum, its minimum cost, and maximum. One state per last grade."""
    states = {s: (0, int(s != visits[0].s), 0) for s in choices[0]}
    for i, include in enumerate(use, 1):
        following = {}
        for s in choices[i]:
            best, maximum = (len(visits)+1, len(visits)+1), -1
            cost = int(s != visits[i].s)
            for prev, (lower, changes, upper) in states.items():
                event = int(include and s-prev >= threshold)
                best = min(best, (lower+event, changes+cost))
                maximum = max(maximum, upper+event)
            following[s] = (*best, maximum)
        states = following
    lo, cost = min(pair[:2] for pair in states.values())
    return lo, cost, max(pair[2] for pair in states.values())


def run(data, schedule, v_drop=1, s_rise=1, erg_drop=20, hidden=1, reader=0):
    for value, low, high in ((v_drop, 1, 4), (s_rise, 1, 4), (erg_drop, 1, 100),
                             (hidden, 0, 4), (reader, 0, 4)):
        if type(value) is not int or not low <= value <= high:
            raise a.Invalid(f"Expected an integer from {low} to {high}.")
    times = a.parse_schedule(schedule)
    eyes = a.parse(data, times)
    animal_ids = {key[0] for key in eyes}
    ans = {k: dict(eligible=0, recorded=0, min_windows=0, max_windows=0,
                   min_changed_at_min=0, min_eyes=0, max_eyes=0,
                   min_animals=0, max_animals=0) for k in NAMES}
    contributing = {(k, level): set() for k in NAMES for level in ('min', 'max')}
    for (animal, side), timeline in eyes.items():
        seq = [timeline[t] for t in times]
        choices = [options(x, hidden, reader) for x in seq]
        ts = [set(a.tags(x, y, v_drop, s_rise, erg_drop)) for x, y in zip(seq, seq[1:])]
        for i, k in enumerate(NAMES):
            flags = [('v_drop' in t and (i % 2 == 0 or 'both' in t)
                      and (i < 2 or 'erg_drop' in t)) for t in ts]
            if not any(flags):
                continue
            m = ans[k]
            m['eligible'] += sum(flags)
            m['recorded'] += sum(f and 'both' in t for f, t in zip(flags, ts))
            lo, changes, hi = optimize(seq, choices, flags, s_rise)
            m['min_changed_at_min'] += changes
            for level, n in (('min', lo), ('max', hi)):
                m[level+'_windows'] += n
                if n:
                    m[level+'_eyes'] += 1
                    contributing[k, level].add(animal)
    for (k, level), animals in contributing.items():
        ans[k][level+'_animals'] = len(animals)
    return dict(schema='same-eye-uncertainty-v1', schedule=times,
                thresholds=dict(v_drop=v_drop,s_rise=s_rise,erg_drop=erg_drop),
                hidden=hidden, reader=reader, animals=len(animal_ids), eyes=len(eyes),
                rows=len(eyes)*len(times), counts=ans)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument('input', type=Path)
    p.add_argument('--schedule', required=True)
    p.add_argument('--v-drop', default='1')
    p.add_argument('--s-rise', default='1')
    p.add_argument('--erg-drop', default='20')
    p.add_argument('--hidden', default='1', help='Maximum categories missed on partial views')
    p.add_argument('--reader', default='0', help='Symmetric structural grade uncertainty')
    args = p.parse_args()
    try:
        with args.input.open('rb') as f:
            data = f.read(a.LIMIT+1)
        result = run(data, args.schedule, a.integer(args.v_drop,1,4),
                     a.integer(args.s_rise,1,4), a.integer(args.erg_drop,1,100),
                     a.integer(args.hidden,0,4), a.integer(args.reader,0,4))
    except a.Invalid as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError:
        print("Could not read the input file.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
