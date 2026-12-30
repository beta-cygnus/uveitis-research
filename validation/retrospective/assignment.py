"""Check the smallest randomization distribution from the cited allocation."""
import argparse
import csv
import hashlib
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, why):
    if not ok:
        raise ValueError(why)


def exact(contrast):
    if not contrast:
        raise ValueError("This illustration needs a nonzero observed difference.")
    support = (contrast, -contrast)
    p_abs = F(sum(abs(x) >= abs(contrast) for x in support), 2)
    p_favored = F(sum(x >= abs(contrast) for x in support), 2)
    return p_abs, p_favored


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--xml', type=Path, help='Optional original NIH manuscript XML')
    args = cli.parse_args()
    with (ROOT/'mouse/means.csv').open(encoding='utf8',newline='') as f:
        rows = list(csv.DictReader(f))
    y = {(int(r['week']),r['series']): F(r['da_b_change_uv']) for r in rows}
    need(len(rows)==len(y)==4, "Published dark b-wave pairs")
    for week,d in [(8,F(108)),(12,F('71.8'))]:
        need(y[week,'Vit_D-15'] - y[week,'Reg-2.3'] == d, "Printed contrast")
        need(exact(d)==(1,F(1,2)), "Two allocations")
        print(week, float(d), "two assignments, absolute-tail fraction 1")
    if args.xml:
        data = args.xml.read_bytes()
        with (HERE/'shayan/sources.csv').open(encoding='utf8',newline='') as f:
            expected = next(r['sha256'] for r in csv.DictReader(f) if r['id']=='nih_xml')
        need(hashlib.sha256(data).hexdigest()==expected, "XML version")
        body = {p.get('id'): ' '.join(''.join(p.itertext()).lower().split())
                for p in ElementTree.fromstring(data).iter('p')}
        for k,terms in {
            'P9':['single experimental cohort', 'no animals or eyes were excluded'],
            'P11':['two cages were randomly assigned','one cage per diet group'],
            'P18':['mouse was the experimental unit','five matched subjects per group'],
            'P21':['6.7','101.3','22.3','94.1'],
            'P31':['cage-level effects cannot be independently separated'],
            'P41':['24.1','25.6','five mouse-level averages']}.items():
            for t in terms:
                need(t in body[k], k)
        print("PASS cohort, assignment, analysis, results, caveat and caption in original XML")


if __name__ == '__main__':
    main()
