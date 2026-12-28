"""Public minipig ERG measurement reports. Never joins by filename order.

Default replay uses the small CSVs. --reports points to the extracted ERG
directory from Zenodo 15130305. PDF replay requires pypdfium2 (tested 5.13.0).
"""
import argparse
import csv
import hashlib
import io
import re
from collections import Counter, defaultdict
from datetime import datetime, date
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAR_SHA = 'd64d3350f7707f84aba58b443a7d5fc582b1f407ea7c8ca2b146b9049f163858'
TABLE = 'Step a [ms] b [ms] a-wave [µV] b-wave [µV] Avgs.'
ROW = re.compile(r'(\d+): (O[DS])-1 (Single|Single 1Hz|Cont\.\d+Hz) '
                 r'(-?\d+\.\d+) (-?\d+\.\d+) (-?\d+\.\d+) (-?\d+\.\d+) (\d+)')
META = ('animal','eye','visit','adapt','day')
VISITS = (('OD','base'),('OD','later'),('OS','later'))


def check(cond, msg='inconsistent record'):
    if not cond:
        raise ValueError(msg)


def report(root, path):
    import pypdfium2 as pdf
    name = path.relative_to(root).as_posix()
    folder, animal, file = name.split('/')
    g = re.fullmatch(r'(DA|LA) (O[DS])( baseline)?\.pdf', file)
    check(g and re.fullmatch('B[0-9]{3}', animal), name)
    adapt, eye, base = g.groups()
    with pdf.PdfDocument(path) as doc:
        check(len(doc) == 1, name)
        s = doc[0].get_textpage().get_text_bounded().replace('\r','')
    ident = re.findall(r'^(B\d{3}),', s, re.M)
    check(ident == [animal] and s.count(TABLE) == 1, name)
    when = re.findall(r'^(\d+/\d+/\d+ \d\d:\d\d) Sex/Age:', s, re.M)
    check(len(when) == 1, name)
    day = datetime.strptime(when[0], '%m/%d/%Y %H:%M').date().isoformat()
    check(re.search('USH1C '+adapt+'[ _]'+eye+', Page: 1', s), name)
    label = 'Dark-adapted Single' if adapt == 'DA' else 'LA[ _]single'
    check(re.search('^1_'+label+' '+eye+'$', s, re.M), name)
    check('DTL Thread\nYes' in s, name)
    v = re.findall(r'(\d+)\.00 µV/div(?: (O[DS]))?', s)
    check(len(v) == 1, name)
    meta = dict(animal=animal, eye=eye, visit='base' if base else 'later',
                adapt=adapt, day=day)
    source = dict(**meta, division_uv=v[0][0], extra_plot_label=v[0][1],
                  path=name, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    rows = []
    for line in s.split(TABLE)[1].strip().splitlines():
        m = ROW.fullmatch(line)
        check(m and m[2] == eye, name + ' table or row-key mismatch')
        rows.append(dict(**meta,step=m[1],label=m[3],a_ms=m[4],b_ms=m[5],
                         a_uv=m[6],b_uv=m[7],averages=m[8]))
    return source, rows


def validate(info, rows):
    check(len(info) == 72 and len(rows) == 288, 'incomplete report inventory')
    check(len({x['sha256'] for x in info}) == len({x['path'] for x in info}) == 72)
    index = {}
    expected = set()
    groups = defaultdict(set)
    for r in info:
        key = tuple(r[k] for k in META[:4])
        animal, eye, visit, adapt = key
        check(key not in index and (eye,visit) in VISITS and adapt in ('DA','LA'))
        path = r['path'].split('/')
        check(len(path)==3 and path[1]==animal and
              path[2]==f'{adapt} {eye}'+(' baseline' if visit=='base' else '')+'.pdf')
        check(r['extra_plot_label'] == ('OD' if eye=='OS' else ''))
        check(r['division_uv'] in {'100','250'})
        check(re.fullmatch('[a-f0-9]{64}',r['sha256']))
        groups[animal].add(path[0])
        index[key] = date.fromisoformat(r['day'])
        for step in range(1, 7 if adapt=='DA' else 3):
            expected.add((*key, str(step)))
    check(len(groups)==12 and all(len(v)==1 for v in groups.values()))
    days = {}
    for animal in groups:
        for eye,visit in VISITS:
            check(index[animal,eye,visit,'DA'] == index[animal,eye,visit,'LA'])
        check(index[animal,'OD','later','DA'] == index[animal,'OS','later','DA'])
        days[animal] = (index[animal,'OD','later','DA']-index[animal,'OD','base','DA']).days
    check(Counter(days.values()) == {53:2,54:10}, days)
    for r in rows:
        key = tuple(r[k] for k in META[:4])
        check(index[key].isoformat()==r['day'])
        step = r['step']
        check((*key,step) in expected, 'unexpected or duplicate step')
        expected.remove((*key,step))
        label = ('Single' if r['adapt']=='DA' else 'Single 1Hz' if step=='1'
                 else 'Cont.30Hz' if r['eye']=='OD' else 'Cont.28Hz')
        check(r['label']==label, str(r))
        check(all(Q(r[k])>=0 for k in ('a_uv','b_uv','a_ms','b_ms')), str(r))
        check(int(r['averages'])>0)
    check(not expected)
    return days


def read(name):
    with (HERE/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def save(name, rows, write):
    f = io.StringIO()
    w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    if write:
        (HERE/name).write_text(f.getvalue(),encoding='utf-8',newline='\n')
    check(f.getvalue()==(HERE/name).read_text(encoding='utf-8'), name)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--reports',type=Path)
    ap.add_argument('--archive',type=Path)
    ap.add_argument('--write',action='store_true')
    a=ap.parse_args()
    if a.archive:
        check(hashlib.sha256(a.archive.read_bytes()).hexdigest()==RAR_SHA, 'source digest')
    if a.reports:
        reports = sorted((report(a.reports,f) for f in a.reports.rglob('*.pdf')),
                         key=lambda x: tuple(x[0][k] for k in META))
        sources = [s for s,_ in reports]
        records = [r for _,rows in reports for r in rows]
    else:
        check(not a.write,'--write requires --reports')
        sources,records = read('reports.csv'),read('printed.csv')
    days=validate(sources,records)
    save('reports.csv',sources,a.write)
    save('printed.csv',records,a.write)
    print('PASS 72 reports, 288 steps, 12 right-eye pairs, days',dict(Counter(days.values())))


if __name__=='__main__':
    main()
