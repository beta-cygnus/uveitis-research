"""Check derived Tang et al. Fig 2 markers. Optional pinned-PDF replay, no network."""
import argparse
import csv
import hashlib
import io
import zlib
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = '00545a660ff736bf37449056c6065edc40cef16d0c412423773c1fc202925410'
FIG2 = 'de01ac27d359c329990689acf0a3010bef017c4c141c36bfa5be9f003e7accc8'
# x for cumulative ranks 0,30, y for percent differences +limit,-limit.
AXES = {'DA10_a': (1380, 1826, 69, 441, 120),
        'DA10_b': (1368, 1837, 730, 1066, 120),
        'PhNR_B': (1389, 1830, 1283, 1709, 160),
        'PhNR_P': (1379, 1790, 1927, 2320, 160)}
BOX = {'b': (194, 609, 672, 1087), 'c': (198, 607, 1284, 1694),
       'f': (752, 1140, 690, 1077), 'g': (757, 1154, 1296, 1702)}
COLUMNS = {'ranks': 'wave,rank,y_px,r_lo,r,r_hi',
           'pairs': 'wave,mark,x_px,y_px,flag,pad_px,s1_lo,s1,s1_hi,s2_lo,s2,s2_hi',
           'agreement': 'wave,mark,x_px,y_px'}


def check(ok, label):
    if not ok:
        raise ValueError(label)


def image(path):
    # The only file supported is the exact CC BY copy specified in README.
    check(path.stat().st_size == 1437800, 'PDF size')
    pdf = path.read_bytes()
    check(hashlib.sha256(pdf).hexdigest() == PAPER, 'PDF version')
    pos = pdf.index(b'stream\r\n', pdf.index(b'/Length 654436')) + 8
    data = zlib.decompress(pdf[pos:pos+654436])
    check(hashlib.sha256(data).hexdigest() == FIG2, 'Figure 2 stream')

    def shade(x, y):
        i = (1869*y+x)*3
        return max(data[i:i+3])
    return shade


def markers(shade, panel):
    """Find compact dark disks without inferring obscured multiplicities."""
    x0, x1, y0, y1 = BOX[panel]
    dark = {(x, y) for y in range(y0+5, y1-5) for x in range(x0+5, x1-5)
            if shade(x, y) < 125}
    ball = [(dx, dy) for dx in range(-3, 4) for dy in range(-3, 4)
            if dx*dx+dy*dy <= 10]
    scores = [(-sum((x+i, y+j) in dark for i, j in ball), x, y) for x, y in dark]
    keep = []
    for neg, x, y in sorted(scores):
        if neg <= -25 and all((x-u)**2+(y-v)**2 >= 16 for u, v in keep):
            keep.append((x, y))
    return sorted(keep)


def rank_y(shade, wave):
    x0, x1, top, bot, _ = AXES[wave]
    out = []
    for i in range(1, 28):  # percentile labels occupy the last three strips
        x = round(x0+(x1-x0)*F(i, 30))
        rows = [v for u in range(x-5, x+6) for v in range(top+5, bot-5)
                if shade(u, v) < 85]
        if i > 25:
            check(not rows, 'unexpected ranks')
        else:
            check(20 <= len(rows) <= 60 and max(rows)-min(rows) <= 12, 'rank')
            out.append(F(min(rows)+max(rows), 2))
    return out


def ratio(wave, y, pad):
    _, _, top, bot, limit = AXES[wave]
    step = F(2*limit, 100*(bot-top))
    r = 1+(F(top+bot, 2)-y)*step
    return r-pad*step, r, r+pad*step


def uv(wave, x, y, pad):
    if wave == 'DA10_b':
        # b: (194.5,1086.5) -> 0, (609,672) -> +1500.
        x, y = x-F(389, 2), F(2173, 2)-y
        dx = dy = F(3000, 829)
    else:
        # c: negative amplitudes. Return positive magnitudes.
        x, y = 607-x, y-1284
        dx, dy = F(100, 409), F(100, 410)
    return tuple((pos+d)*scale for pos, scale in [(x, dx), (y, dy)]
                 for d in [-pad, 0, pad])


def formatted(values):
    """Publish enough decimal figures for arithmetic, rounding bounds out."""
    for i, v in enumerate(values):
        step = [int, round, lambda z: -((-z)//1)][i % 3]
        check(v > 0, 'positive magnitude')
        t = step(v*10**8)
        yield f'{t//10**8}.{t%10**8:08d}'


def derive(readings):
    out = {k: [val.split(',')] for k, val in COLUMNS.items()}
    for wave, ys in readings['ranks'].items():
        check(len(ys) == 25 and ys == sorted(ys, reverse=True), 'ordered ranks')
        for i, y in enumerate(ys, 1):
            out['ranks'].append([wave, i, f'{float(y):.1f}', *formatted(ratio(wave, y, 3))])
    for wave, expected, intercept in [('DA10_b', 24, 1281), ('PhNR_B', 25, 1892)]:
        dots = readings['pairs'][wave]
        dual = readings['agreement'][wave]
        for pts in [dots, dual]:
            check(len(pts) == expected and sorted(set(pts)) == pts, 'marker count/order')
        for i, (x, y) in enumerate(dots, 1):
            near = any(0 < (x-u)**2+(y-v)**2 <= 64 for u, v in dots)
            line = abs(x+y-intercept) <= 6
            flag = 'close' if near else ('line' if line else 'isolated')
            pad = 5 if near else (4 if line else 3)
            out['pairs'].append([wave, i, x, y, flag, pad, *formatted(uv(wave, x, y, pad))])
        for i, (x, y) in enumerate(dual, 1):
            out['agreement'].append([wave, i, x, y])
    return out


def readback():
    rows = {}
    for name in COLUMNS:
        with (HERE/(name+'.csv')).open(encoding='ascii') as f:
            rowset = {}
            for rec in csv.DictReader(f):
                value = F(rec['y_px']) if name == 'ranks' else (int(rec['x_px']), int(rec['y_px']))
                rowset.setdefault(rec['wave'], []).append(value)
            rows[name] = rowset
    return rows


def replay(pdf, write=False):
    if pdf:
        shade = image(pdf)
        raw = {'ranks': {w: rank_y(shade, w) for w in AXES},
               'pairs': {'DA10_b': markers(shade, 'b'), 'PhNR_B': markers(shade, 'c')},
               'agreement': {'DA10_b': markers(shade, 'f'), 'PhNR_B': markers(shade, 'g')}}
    else:
        check(not write, 'regeneration needs --pdf')
        raw = readback()
    check(list(raw['ranks']) == list(AXES), 'waves')
    tabs = derive(raw)
    for name, table in tabs.items():
        buf = io.StringIO()
        csv.writer(buf, lineterminator='\n').writerows(table)
        file = HERE/(name+'.csv')
        if write:
            file.write_bytes(buf.getvalue().encode('ascii'))
        check(file.read_text(encoding='ascii') == buf.getvalue(), name)
    return raw


def cover(edges):
    """Maximum number of distinct compatible markers, discarding the assignment."""
    used = {}

    def augment(i, seen):
        for j in edges[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in used or augment(used[j], seen):
                used[j] = i
                return 1
        return 0
    return sum(augment(i, set()) for i in range(len(edges)))


def project(wave, first, second):
    """Project original scatter center to a mean-difference panel."""
    mean = (first+second)/2
    delta = second-first
    if wave == 'DA10_b':
        return F(1503, 2)+mean*F(388, 1600), F(3531, 4)-delta*F(775, 4000)
    # g labels for negative amplitudes -100 to -20 at x=756 to x=1081.
    return 756+(100-mean)*F(325, 80), 1499+delta*F(406, 120)


def agreement(raw, w, wiggle):
    left, right = raw['pairs'][w], raw['agreement'][w]
    edges = []
    for x, y in left:
        _, a, _, _, b, _ = uv(w, x, y, 0)
        mx, my = project(w, a, b)
        edges.append([j for j, (u, v) in enumerate(right)
                      if max(abs(mx-u), abs(my-v)) <= wiggle])
    return cover(edges)


def rank_match(raw, w, sign, denominator, pad):
    targets = [ratio(w, y, 3) for y in raw['ranks'][w]]
    edges = []
    for x, y in raw['pairs'][w]:
        a, _, b, c, _, d = uv(w, x, y, pad)
        # Range of 1 + sign*(second-first)/denominator over the pixel box.
        def value(first, second):
            den = first if denominator == 1 else second
            return 1+sign*(second-first)/den
        lo, hi = sorted((value(a, d), value(b, c)))
        edges.append([j for j, (u, _, v) in enumerate(targets) if lo <= v and u <= hi])
    return cover(edges)


def counts(wave, ys, pad):
    intervals = [ratio(wave, y, pad) for y in ys]
    out = [(sum(hi <= F(4, 5) for lo, _, hi in intervals),
            sum(lo <= F(4, 5) for lo, _, hi in intervals))]
    for p in [5, 10, 20]:
        k = F(100+p, 100-p)
        out.append((sum(hi < 1/k or lo > k for lo, _, hi in intervals),
                    sum(lo < 1/k or hi > k for lo, _, hi in intervals)))
    return out


def verify(raw):
    expected = {'DA10_a': [(3, 4), (18, 20), (10, 12), (3, 3)],
                'DA10_b': [(4, 6), (22, 22), (13, 15), (4, 5)],
                'PhNR_B': [(6, 7), (17, 21), (12, 13), (6, 8)],
                'PhNR_P': [(7, 8), (19, 22), (16, 18), (9, 10)]}
    for w, ys in raw['ranks'].items():
        check(counts(w, ys, 3) == expected[w], 'threshold counts')
        print(w, 'padding (px), >=20% decrease, incompatible at 5%, 10%, 20%')
        for p in [0, 2, 3, 5]:
            print(p, *counts(w, ys, p))
    for w, expected_cover in [('DA10_b', [24, 20, 15, 19]), ('PhNR_B', [25, 18, 20, 18])]:
        n = agreement(raw, w, 2)
        match = [rank_match(raw, w, sign, den, 3) for sign in (1, -1) for den in (1, 2)]
        check(match == expected_cover and n == match[0], 'plot cross-check')
        print(w, 'agreement matches', n, 'rank matches (+/1,+/2,-/1,-/2)', *match)
    print('PASS Tang Fig 2 | 100 ordered changes, 49 scatter centers, 49 agreement centers')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pdf', type=Path, help='local PMC12436515.1 PDF')
    cli.add_argument('--write', action='store_true', help='recreate three CSVs from pinned PDF')
    args = cli.parse_args()
    verify(replay(args.pdf, args.write))
