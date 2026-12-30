"""Independent release checks outside the fixed 75-command timing plan."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from replay import job
from time import perf_counter
import check_all

COMMANDS = """third/fouraudit/partition.py threshold/build.py threshold/oracle/oracle.py
threshold/test.cjs threshold/oracle/compare.cjs""".split()


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--workers', type=int, default=4, choices=range(1,5))
    p.add_argument('--browser', action='store_true')
    p.add_argument('--all',action='store_true',help='Use one queue for the wave and supplemental checks.')
    args=p.parse_args()
    commands=COMMANDS+(['threshold/browser.cjs'] if args.browser else [])
    if args.all:
        main=check_all.roster(args.browser)
        # Start the two long scans, chart proof and batch together.
        commands=main[:4]+commands[:1]+main[4:]+commands[1:]
        if len(set(commands))!=len(commands) or len(commands)!=(81 if args.browser else 79):
            raise RuntimeError("Unexpected combined job set")
    tic=perf_counter()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        checks=list(pool.map(job,commands))
    duration=perf_counter()-tic
    for name,t in checks:
        if not args.all or t>2:
            print(f'{t:7.3f}  {name}')
    if [k for k,t in checks]!=commands:
        raise ValueError('Missing check')
    label='combined checks' if args.all else 'additional checks outside the timed suite'
    print('PASS',len(checks),label,f'in {duration:.2f} seconds')


if __name__=='__main__':
    main()
