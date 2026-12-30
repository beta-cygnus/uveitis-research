"""Aggregate replay for Detection.md. No network, third-party packages or eye records."""
import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
import xml.etree.ElementTree as ET


# Morrison et al. Tables 2 and 5. Ordered by submitted or acceptable view count.
SUBMITTED = (34, 48, 152, 339, 7332)  # 1 to 5
ACCEPTABLE = (57, 104, 167, 408, 1126, 6043)  # 0 to 5
TABLE = (  # analyzed, positive on both, image negative only, exam negative only, both negative
    (725, 32, 16, 124, 553),
    (1118, 43, 21, 116, 938),
    (5976, 576, 126, 938, 4336),
)
# Alhelaly et al. Figure 2. Entering, unavailable, quality or protocol, other, retained.
FLOW = ((432, 63, 72, 30, 267), (267, 44, 6, 20, 197), (197, 31, 9, 14, 143))
HASHES = {
    'PMC5156479.1.xml': 'cf17e10fbea2d7198c11bbe56df564214ffe39eb93bf3c0de63e9a18085c820f',
    'PMC12995472.1.xml': '024cab409811bdfea28599dcfa385a55a498a63e3d3a3395ee7558c708d76b0a',
    'gr2.jpg': 'a65f03204d5a02fd3d89060fbb39076b17719d8c34c5c12e004c59bc10d6597d',
    'mmc1.pdf': 'c41af35013a73a3fa486ae7a8b1e25b102ae9069a6bb5c8690c6784042136077',
}


def verify(folder):
    for name, expected in HASHES.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == expected, name
    paper = ET.parse(folder / 'PMC5156479.1.xml')

    def rows(number):
        for row in paper.findall(f'.//table-wrap[@id="T{number}"]//tbody/tr'):
            yield [''.join(cell.itertext()).strip() for cell in row]

    counts = [int(row[1].split()[0]) for row in rows(2) if row[0].isdigit()]
    assert tuple(counts) == SUBMITTED + ACCEPTABLE
    assert tuple(tuple(int(row[k]) for k in (1, 2, 3, 5, 6))
                 for row in rows(5) if row[1].isdigit()) == TABLE
    fast = ' '.join(''.join(ET.parse(folder / 'PMC12995472.1.xml').getroot().itertext()).split())
    for part in ('432 eyes from 216 patients', '165 eyes from 95 patients',
                 '267 eyes from 147 patients', '197 eyes from 109 patients',
                 '143 eyes from 79 patients', 'r = 0.983'):
        assert part in fast
    print('Verified four source files, e-ROP cells and FAST text. Figure counts entered by hand.')


def replay():
    assert sum(SUBMITTED) == sum(ACCEPTABLE) == 7905
    assert all(n == tp + fn + fp + tn for n, tp, fn, fp, tn in TABLE)
    assert all(row[0] <= available for row, available
               in zip(TABLE, (sum(ACCEPTABLE[:4]), *ACCEPTABLE[4:])))
    total = sum(row[0] for row in TABLE)
    positive = sum(row[1] + row[2] for row in TABLE)
    assert (positive, total) == (814, 7819)
    assert TABLE[1][0] - SUBMITTED[3] == 779
    p = Fraction(positive, total)
    rates = []
    for n, tp, fn, fp, tn in TABLE:
        rates.append((p * Fraction(tp, tp + fn), (1 - p) * Fraction(fp, fp + tn)))
        print(f'n={n}  negative among positives={fn}/{tp+fn}  positive among negatives={fp}/{fp+tn}'
              f'  standardized positive={float(sum(rates[-1])):.2%}')
    for (t0, f0), (t1, f1) in zip(rates, rates[1:]):
        print('Change in percentage points (total, sensitivity term, false-positive term)',
              *(f'{100 * float(x):+.2f}' for x in (t1 + f1 - t0 - f0, t1 - t0, f1 - f0)))
    assert rates[1][0] > rates[0][0] and sum(rates[1]) < sum(rates[0])
    assert all(row[0] == sum(row[1:]) for row in FLOW)
    assert all(first[-1] == second[0] for first, second in zip(FLOW, FLOW[1:]))
    assert tuple(sum(row[i] for row in FLOW[1:]) for i in (1, 2, 3)) == (75, 15, 34)
    losses = FLOW[0][-1] - FLOW[-1][-1]
    low = FLOW[1][2]
    high = low + FLOW[2][2]
    expected_excluded = 216 - (FLOW[0][-1] - 147)
    assert (losses, low, high, expected_excluded) == (124, 6, 15, 96)
    print(f'FAST {low} to {high} possible quality codes among {losses} post-baseline losses.'
          f' Baseline excluded people implied {expected_excluded}, text reports 95.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--sources', type=Path)
    args = parser.parse_args()
    if args.sources:
        verify(args.sources)
    replay()
