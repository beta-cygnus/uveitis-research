"""Deterministic within-eye count sensitivity. Does not estimate transmission."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from io import StringIO
from pathlib import Path

HERE=Path(__file__).resolve().parent
ERRORS={'printed':F(0),'three_integer_scans':F(1,3),'half_unit':F(1,2),
        'one_count':F(1),'two_counts':F(2)}
FIELDS=(F(1),F(5,4),F(2),F(4))
GAINS=(F(1),F(5,4),F(2),F(4),F(8),F(16))


def pairs():
    with (HERE/'observations.csv').open(encoding='utf8') as file:
        raw=list(csv.DictReader(file))
    d={(r['animal'],int(r['day'])):r for r in raw}
    assert len(raw)==len(d)==8 and all(r['side']=='R' for r in raw)
    for animal in sorted({r['animal'] for r in raw}):
        x,y=(d[animal,t] for t in (15,21))
        if any(r['oct_vitreous']=='slash_zero' for r in (x,y)):
            assert x['oct_vitreous']==y['oct_vitreous']=='slash_zero'
            continue
        flag=any(r['consolidation']!='absent' for r in (x,y))
        yield animal,int(x['oct_vitreous']),int(y['oct_vitreous']),int(flag)


def floor4(v):
    return f'{(v*10000//1)/10000:.4f}'


def calc(a,b,err,field,cap):
    early=a+err
    late=max(F(0),b-err)
    required=late/(field*early)
    missed=1-1/required if required>1 else F(0)
    gap=max(F(0),late-cap*field*early)
    ratio=required/cap
    assert (ratio<=1)==(gap==0)
    return required,missed,gap,ratio


def results():
    for eye,a,b,flag in pairs():
        for (rule,err),f,g in product(ERRORS.items(),FIELDS,GAINS):
            minimum,missed,gap,ratio=calc(a,b,err,f,g)
            yield dict(animal=eye,consolidation_caution=flag,scenario=rule,
                       field_cap=str(f),detection_cap=str(g),
                       min_detection_ratio_no_rise=floor4(minimum),
                       min_early_missed_fraction_no_rise=floor4(missed),
                       gap_per_scan=floor4(gap),min_burden_ratio=floor4(ratio),
                       compatible_with_no_rise=int(gap==0))


def tests():
    assert list(pairs())==[('EAU1',38,47,1),('EAU2',4,62,0)]
    assert calc(4,62,F(0),F(1),F(2))==(F(31,2),F(29,31),F(54),F(31,4))
    assert calc(38,47,F(0),F(1),F(47,38))[2]==0
    assert calc(4,62,F(1,3),F(1),F(1))[0]==F(185,13)
    # Exhaust possible three-scan integer totals under nearest rounding.
    for _,a,b,_ in pairs():
        fits=lambda y:[F(z,3) for z in range(3*y-3,3*y+4) if abs(F(z,3)-y)<F(1,2)]
        for f,g in product(FIELDS,GAINS):
            contrasts=[(y/x/f,max(0,y-x*f*g)) for x,y in product(fits(a),fits(b))]
            out=calc(a,b,F(1,3),f,g)
            assert out[0]==min(x for x,y in contrasts)
            assert out[2]==min(y for x,y in contrasts)


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    tests()
    rows=list(results())
    assert len(rows)==240
    s=StringIO()
    w=csv.DictWriter(s,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    out=HERE/'detection.csv'
    if args.write:
        out.write_text(s.getvalue(),encoding='ascii',newline='\n')
    assert out.read_text(encoding='ascii')==s.getvalue()
    print('PASS 240 detection scenarios, three-scan rounding extremes and missing keys')


if __name__=='__main__':
    main()
