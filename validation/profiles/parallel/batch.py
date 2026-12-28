"""Check the archived profile benchmark, replay its results, or run a new trial."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
from multiprocessing import get_context
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import json
import os
import platform
import sys

HERE = Path(__file__).resolve().parent
WORKERS = (1, 2, 4)
ORDER = tuple(n for block in permutations(WORKERS) for n in block)
RANGES = ((F(1), F(1)), (F(1), F(2)), (F(1, 2), F(2)))
ERRORS = tuple(F(n, 100) for n in (0, 5, 10, 20))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    text = json.dumps(data, sort_keys=True, separators=(',', ':'), default=str)
    return sha256(text.encode()).hexdigest()


def setup(base):
    global oracle, solver
    sys.path.insert(0, str(base))
    import independent as oracle
    import profile_bounds as solver


def job(data):
    s, x, y = data
    within = max((a-b)/(a+b) for peaks in (x, y)
                 for i, a in enumerate(peaks) for b in peaks[i:])
    rows = []
    for lo, hi in RANGES:
        inputs = s, x, y, lo, hi
        profile = solver.prepare(*inputs)
        require(within == profile.order_error(), 'Within-visit order mismatch')
        loss, q = profile.requirement()
        require(loss == oracle.optical_error(*inputs) and lo <= q <= hi, 'Minimum mismatch')
        knots = solver.witness(s, x, y, q, 1, loss)
        curve = dict(knots)
        require([k for k, _ in knots] == sorted(set(s) | {q*v for v in s}), 'Input mismatch')
        values = list(curve.values())
        require(min(values) > 0 and sorted(values) == values, 'Invalid curve')
        for level, a, b in zip(s, x, y):
            require(max(abs(a/curve[level]-1), abs(b/curve[q*level]-1)) <= loss,
                    'Witness outside tolerance')
        allowed = []
        for e in ERRORS:
            parts = profile.intervals(e)
            require(parts == oracle.accepted(*inputs, e), 'Scale intervals mismatch')
            require(oracle.contains(parts, 1) == (loss <= e), 'Fixed scale mismatch')
            allowed.append(parts)
        rows.append((within, loss, q, knots, allowed))
    return digest((data, rows))


def batch(base, n):
    start = perf_counter_ns()
    solver.transitions.cache_clear()
    jobs = list(oracle.rabbits(base.parents[1] / 'repeat' / 'pairs.csv'))
    require(len(jobs) == 80, 'Expected 80 profiles')
    if n == 1:
        results = list(map(job, jobs))
    else:
        with ProcessPoolExecutor(n, mp_context=get_context('spawn'), initializer=setup,
                                initargs=(base,)) as pool:
            results = list(pool.map(job, jobs, chunksize=1))
    answer = digest(results)
    return dict(workers=n, elapsed_ns=perf_counter_ns()-start, result_sha256=answer)


def sources(base):
    files = [HERE / 'Plan.md', Path(__file__), base / 'independent.py',
             base / 'profile_bounds.py', base.parents[1] / 'repeat' / 'pairs.csv']
    return {f.name: sha256(f.read_text(encoding='utf-8').encode()).hexdigest() for f in files}


def now():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')


def measure(base):
    trial = dict(protocol='profiles-1', sources=sources(base), os=platform.system(),
                 python=platform.python_version(), implementation=platform.python_implementation(),
                 logical_cpus=os.cpu_count(), start=now(), runs=[])
    for n in ORDER:
        row = batch(base, n)
        trial['runs'].append(row)
        require(row['result_sha256'] == trial['runs'][0]['result_sha256'], 'Output changed')
    trial['end'] = now()
    trial['digest'] = digest(trial)
    return trial


def report(trial, base):
    require(trial['protocol'] == 'profiles-1' and
            digest({k:v for k,v in trial.items() if k != 'digest'}) == trial['digest'],
            'Invalid measurement log')
    require(trial['sources'] == sources(base), 'Benchmark sources changed')
    rows = trial['runs']
    require(tuple(r['workers'] for r in rows) == ORDER, 'Run order changed')
    require(all(type(r['elapsed_ns']) is int and r['elapsed_ns'] > 0 for r in rows), 'Duration')
    hashes = {r['result_sha256'] for r in rows}
    require(len(hashes) == 1 and len(bytes.fromhex(next(iter(hashes)))) == 32, 'Result mismatch')
    med = {n: median(F(r['elapsed_ns'], 10**9) for r in rows if r['workers'] == n)
           for n in WORKERS}
    t1, t2, t4 = med.values()
    f = 2*t2/t1 - 1
    predicted = t1*(f + (1-f)/4)
    error = abs(predicted-t4)/t4
    hit = 0 <= f <= 1 and error <= F(1, 10)
    print('18 batches, 240 scenarios each, common result', next(iter(hashes)))
    for n, t in med.items():
        print(f'{n} worker(s), {float(t):.6f} s median, {float(t1/t):.3f}x speedup')
    print(f'f = {float(f):.5f}, predicted 4-worker median {float(predicted):.6f} s, '
          f'error {float(error):.2%}, {"pass" if hit else "miss"}')
    print(f'T4 - T1/4 = {float(t4-t1/4):+.6f} s, T4 - T2 = {float(t4-t2):+.6f} s')
    print('Fastest median at', min(med, key=med.get), 'worker(s)')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, default=HERE.parent, help='validation/profiles folder')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--run', type=Path, metavar='NEW.json', help='Run all 18 timed batches')
    mode.add_argument('--replay', action='store_true', help='Check one serial output against log')
    parser.add_argument('--log', type=Path, default=HERE / 'times.json', help='Log to check')
    args = parser.parse_args()
    base = args.base.resolve()
    if args.run:
        require(not args.run.exists(), 'Use a new file for timing')
        setup(base)
        trial = measure(base)
        report(trial, base)
        with args.run.open('x', encoding='utf-8', newline='\n') as file:
            json.dump(trial, file, indent=2)
            file.write('\n')
    else:
        trial = json.loads(args.log.read_text(encoding='utf-8'))
        report(trial, base)
        if args.replay:
            setup(base)
            require(batch(base, 1)['result_sha256'] == trial['runs'][0]['result_sha256'],
                    'Replay disagrees with archived results')
            print('Fresh serial computation agrees.')


if __name__ == '__main__':
    main()
