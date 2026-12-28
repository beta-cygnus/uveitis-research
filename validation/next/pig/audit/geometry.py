"""Signed display geometry of the 72 archived ERG PDF reports. Standard library only."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
from pathlib import Path
import re
import zlib

HERE = Path(__file__).resolve().parent
KEY = ('animal', 'eye', 'visit', 'adapt')
FIELDS = (*KEY, 'step', 'nx', 'ax', 'bx', 'ny', 'ay', 'by', 'fit')


def check(ok, label):
    if not ok:
        raise ValueError(label)


def indexed(path, fields):
    with path.open(encoding='utf8', newline='') as f:
        rows = list(csv.DictReader(f))
    out = {tuple(r[x] for x in fields): r for r in rows}
    check(len(out) == len(rows), 'duplicate key')
    return out


def lines(t, stroke):
    """Coordinates as integers in 0.16 graph units. Positive y runs down the page."""
    pat = r'(?m)^' + re.escape(stroke) + r' w\n([\d.]+) ([\d.]+) m\n([\d.]+) ([\d.]+) l\nS'
    return [tuple(round(float(v) / .16) for v in g) for g in re.findall(pat, t)]


LAGS = (*KEY, 'intervals', 'start', 'loss_28', 'loss_30')


def cycle_loss(y, intervals, start, hz):
    """One-period lag in samples = 5 * intervals / Hz. Interpolate in units of 1/420."""
    lag, rem = divmod(5*intervals, hz)
    # Both lags available for i=0..419 on a 512-point plot.
    return sum(((y[i]-y[i+lag])*420 - (y[i+lag+1]-y[i+lag])*rem*(420//hz))**2
               for i in range(start,420))


def raw_report(blob, meta, table, lags):
    """Only the deposited edition is supported. No PDF interpreter or PDF rendering."""
    parts = []
    for m in re.finditer(rb'/Length (\d+)[^\n]*\n>>\nstream\n', blob):
        b = blob[m.end():m.end()+int(m[1])]
        parts.append((zlib.decompress(b) if b.startswith(b'x') else b).decode('latin1'))
    maps = [{g: chr(int(x, 16)) for g, x in re.findall(
        r'<([0-9A-F]{4})> <([0-9A-F]{4})>', p.split('beginbfchar')[1])}
            for p in parts if 'beginbfchar' in p]
    t = ''.join(p for p in parts if '1.120 w' in p or '/F5 ' in p)
    data = defaultdict(list)
    for f, txt in re.findall(r'/F(\d+)\s+[\d.]+\s+Tf\n.+?Tm\n\[(.+?)\] TJ', t):
        data[f].append(''.join(maps[int(f)-1][x] for x in re.findall('<(.*?)>', txt)))
    animal, eye, visit, adapt = key = tuple(meta[k] for k in KEY)
    n = 6 if adapt == 'DA' else 2
    check(any(x.startswith(animal+',') for x in data['1']), 'animal code')
    check(data['2'][-3*n:] == ['b','a','N']*n, 'marker labels')
    day = datetime.strptime(data['2'][4].split()[0], '%m/%d/%Y').date().isoformat()
    check(day == meta['day'] and data['1'][-1] == '20.0 ms/div', 'date or time scale')
    check(meta['division_uv'] + '.00 µV/div' in data['1'], 'vertical scale')
    check(data['4'][:6] == ['Step','a [ms]','b [ms]','a-wave [µV]','b-wave [µV]','Avgs.']
          and len(data['5']) == 5*n, 'table columns')

    grid = lines(t, '0.800')
    tr = lines(t, '1.120')
    marks = lines(t, '0.960')
    # Horizontal arms of the separate crosses. The drawing order is last row first.
    cr = [((x+u)//2, y) for x,y,u,v in marks if u-x == 70 and y == v][::-1]
    check(len(tr) == n*511 and len(cr) == n*3, 'marker or segment count')
    origin = tr[0][0]
    check(origin == (484 if eye == 'OD' else 2668), 'side of graph')
    check(sum(v-y == 1141 and x == u and x >= origin for x,y,u,v in grid) == 10
          and sum(u-x == 2140 and x == origin and y == v for x,y,u,v in grid) == 2*n+1,
          'plot divisions')
    if adapt == 'LA':
        ticks = [x-origin for x,y,u,v in marks if x == u and v-y == 140]
        check(ticks == [355,716,1072,1428,1784], 'repeated tick offsets')

    for j in range(n):
        k = (*key, str(j+1))
        r = table[k]
        check(data['4'][6+j] == f"{j+1}: {eye}-1 {r['label']}" and r['day'] == day, 'step')
        check([v.strip() for v in data['5'][5*j:5*j+5]] ==
              [r[f] for f in ('a_ms','b_ms','a_uv','b_uv','averages')], 'printed values')
        seg = tr[511*j:511*(j+1)]
        pts = [s[:2] for s in seg]+[seg[-1][2:]]
        check([s[2:] for s in seg] == pts[1:] and pts[0][0] == origin
              and pts[-1][0] == origin+2140, 'trace continuity')
        if adapt == 'LA' and j == 1:
            y = [pt[1] for pt in pts]
            for intervals in (511,512):
                for start in (0,128):
                    loss = [cycle_loss(y,intervals,start,hz) for hz in (28,30)]
                    lags.append((*key,*map(str, (intervals,start,*loss))))
        p = cr[3*j:3*j+3]  # N, a, b
        fit = max(min(max(abs(x-u), abs(y-v)) for u,v in pts) for x,y in p)
        offsets = [point[d]-pts[0][d] for d in (0,1) for point in p]
        yield (*k, *map(str, offsets), str(fit))


def extract(root, reports, table):
    rows, lags = [], []
    for k, r in sorted(reports.items()):
        _, animal, file = r['path'].split('/')
        src, = root.glob('*/'+animal+'/'+file)
        b = src.read_bytes()
        check(hashlib.sha256(b).hexdigest() == r['sha256'], 'report edition')
        rows.extend(raw_report(b, r, table, lags))
    return rows, lags


def frequencies(reports, lags):
    keys = {(*k,i,s) for k in reports if k[3]=='LA'
            for i in ('511','512') for s in ('0','128')}
    check(keys == lags.keys() and len(keys) == 144, 'incomplete lag tests')
    for eye,visit in (('OD','base'), ('OD','later'), ('OS','later')):
        for i,s in (('511','0'), ('511','128'), ('512','0'), ('512','128')):
            vals = [(int(r['loss_28']),int(r['loss_30'])) for k,r in lags.items()
                    if k[1:3] == (eye,visit) and k[4:] == (i,s)]
            check(len(vals) == 12 and all(a > b > 0 for a,b in vals), 'lag preference')
            if (i,s) == ('511','0'):
                ratios = [a/b for a,b in vals]
                print(f'LA2 {eye} {visit} lower discrepancy at 30 Hz in 12/12, '
                      f'loss ratios {min(ratios):.3f} to {max(ratios):.3f}')


def summarize(reports, table, points):
    check(len(reports) == 72 and len(table) == 288 and points.keys() == table.keys(),
          'incomplete series')
    flagged = defaultdict(list)
    stats = defaultdict(Counter)
    max_a = max_b = max_t = 0
    for k, m in points.items():
        animal, eye, visit, adapt, step = k
        row = table[k]
        nx, ax, bx, ny, ay, by, fit = (int(m[c]) for c in FIELDS[5:])
        check(fit <= 1 and 0 <= nx < ax and 0 <= nx < bx, 'marker alignment')
        # Grid spans 1141 quanta vertically, 2140 horizontally (200 ms).
        div = 14 if adapt == 'DA' else 6
        uv = int(reports[k[:4]]['division_uv'])
        a = ay-ny
        b = ay-by
        da = abs(abs(a) - float(row['a_uv'])*1141/(uv*div))
        db = abs(abs(b) - float(row['b_uv'])*1141/(uv*div))
        at, bt = float(row['a_ms']), float(row['b_ms'])
        dt = max(abs(ax-at*10.7), abs(bx-bt*10.7))
        check(max(da, db, dt) <= 2 and (bx <= ax) == (bt <= at), 'geometry mismatch')
        max_a, max_b, max_t = max(max_a, da), max(max_b, db), max(max_t, dt)
        s = stats[adapt + step]
        s.update(rows=1, reversed_a=a < -2, small_a=abs(a) <= 2,
                 reversed_b=b < -2, small_b=abs(b) <= 2, timing=bt <= at)
        if a < -2 or b < -2 or bt <= at:
            flagged[k[:4]].append(step)
        if k == ('B422','OD','base','DA','6'):
            check((nx, ny, ay, by) == (16,81,1,-10), 'worked example')
    print('Step rows a_reversed a_small b_reversed b_small timing')
    for name, r in sorted(stats.items()):
        print(name, *r.values())
    print('Max deviations in graph units, amplitude a / amplitude b / time',
          *(round(.16*x, 4) for x in (max_a,max_b,max_t)))
    expect = {('B422','OD','base','DA'):list('123456'),
              ('B435','OD','base','DA'):['1'], ('B422','OS','later','DA'):['1']}
    check(dict(flagged) == expect, 'unexpected orientation or timing flags')
    for first in (1,2,3):
        pairs = defaultdict(list)
        for k,m in points.items():
            if k[1] == 'OD' and k[3] == 'DA' and int(k[4]) >= first:
                pairs[k[0]].append((int(m['ay'])-int(m['ny']), int(m['ay'])-int(m['by']),
                                    int(m['bx'])-int(m['ax'])))
        check(len(pairs) == 12 and all(len(v)==2*(7-first) for v in pairs.values()), 'pairs')
        clear = [sum(all(min(a,b) >= cutoff and t>0 for a,b,t in v) for v in pairs.values())
                 for cutoff in (-2,3)]
        check(clear == {1:[10,0], 2:[11,9], 3:[11,11]}[first], 'series sensitivity')
        print(f'OD steps {first}–6, pairs without flags / additionally require resolved signs',
              *clear, 'of 12')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pig', type=Path, default=HERE.parent, help='folder with printed.csv, reports.csv')
    p.add_argument('--raw', type=Path, help='original ERG directory with the 72 PDF reports')
    p.add_argument('--create', action='store_true', help='create both absent audit tables from --raw only')
    args = p.parse_args()
    reports = indexed(args.pig/'reports.csv', KEY)
    table = indexed(args.pig/'printed.csv', FIELDS[:5])
    paths = (HERE/'markers.csv', HERE/'lags.csv')
    if args.create and not args.raw:
        p.error('--create requires --raw')
    if args.raw:
        if args.create:
            check(not any(p.exists() for p in paths), 'audit tables already present')
        audit = extract(args.raw, reports, table)
        for path, header, rows in zip(paths, (FIELDS,LAGS), audit):
            if args.create:
                with path.open('x', encoding='utf8', newline='') as f:
                    csv.writer(f, lineterminator='\n').writerows([header,*rows])
            with path.open(encoding='utf8', newline='') as f:
                check([tuple(x) for x in csv.reader(f)] == [header,*rows], 'raw replay')
        print('72 original reports matched the marker, lag and numeric tables.')
    summarize(reports, table, indexed(paths[0], FIELDS[:5]))
    frequencies(reports, indexed(paths[1], LAGS[:6]))


if __name__ == '__main__':
    main()
