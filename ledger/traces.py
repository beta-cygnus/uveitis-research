"""Check published trace heights. Optional extraction uses pypdf and Pillow, offline."""
import argparse
import csv
from pathlib import Path
import hashlib
import io
import itertools
import statistics
import collections
import json

HERE = Path(__file__).resolve().parent
SHA256 = '27bae6d077a67d3eb35b265a6b3cfa00300fd17486e5f9f1a4e7b0886b8896bf'
ROWS = ('control', 'E1', 'E2', 'E3')
DAYS = (6, 18, 26, 34, 37)
LABELS = ('row', 'day', 'trough_x', 'trough_y', 'peak_x', 'peak_y', 'baseline_ink_px', 'height_px')

def extract(path):
    from pypdf import PdfReader
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError('Different PDF, coordinates are specific to the reviewed scan.')
    img = PdfReader(io.BytesIO(data)).pages[2].images[0].image
    if img.size != (4248, 5886) or img.mode != '1':
        raise ValueError('Expected the original bilevel page.')
    pix = img.load()
    # Page coordinate units are half-points from the upper left. Native image in
    # the PDF is 600 dpi, drawn from (4.80, 3.36) points with no rotation.
    def x(u):
        return round((u - 9.60) / 0.24)
    def y(v):
        return round((v - 6.72) / 0.24)
    def edge(xs, ys):
        # Require a horizontal pair of dark pixels against speckles.
        for j in ys:
            for i in xs:
                if not pix[i, j] and not pix[i + 1, j]:
                    return (i, j)
        raise ValueError('Unresolved plotted segment')

    rows = []
    for name, (top, bottom) in zip(ROWS, [(147,225),(276,354),(423,482),(531,626)]):
        ys = range(y(top), y(bottom))
        for day, mark in zip(DAYS, [204.7, 360.5, 515, 670.5, 829]):
            # On close inspection the stimulus arrow touches E3's day 26 line.
            # Exclude that height. At day 34 it is clear after limiting x.
            before = (4.0 if day==34 else 5.4) if name == 'E3' else 11
            low = edge(range(x(mark-before), x(mark)), reversed(ys))
            high = edge(range(x(mark), x(mark+42)), ys)
            ink = [sum(not pix[i,j] for j in ys) for i in range(x(mark+66), x(mark+88))]
            if name=='E3' and day==26:
                low=(None,None)
            rows.append([name, day, *low, *high, round(statistics.median(ink)),
                         low[1]-high[1] if low[1] is not None else None])
    return rows

def render(rows):
    stream = io.StringIO()
    csv.writer(stream,lineterminator='\n').writerows([LABELS]+rows)
    return stream.getvalue()

def load():
    with (HERE/'traces.csv').open(encoding='utf8') as fp:
        reader = csv.reader(fp)
        if tuple(next(reader)) != LABELS:
            raise ValueError('Unexpected trace columns')
        return [[k,*(int(v) if v else None for v in r)] for k,*r in reader]

def analyze(rows):
    if [(k,t) for k,t,*_ in rows]!=list(itertools.product(ROWS,DAYS)):
        raise ValueError('Unexpected displayed traces')
    heights = {}
    for k,t,x1,y1,x2,y2,w,h in rows:
        if (k,t)==('E3',26):
            if any(z is not None for z in (x1,y1,h)):
                raise ValueError('Ambiguous E3 day 26 must remain missing')
            continue
        if not (0 <= x1 < x2 < 4248 and 0 <= y2 < y1 < 5886 and y1-y2==h and w>0):
            raise ValueError('Coordinate or dimension error')
        heights[k,t]=h
    # Stress size = maximum of the median line thicknesses in the 20 tail windows.
    stroke = max(z[-2] for z in rows)
    print('Source pixels per extremum, single stress',stroke)
    out=[]
    e2 = heights['E2',37]
    for label,gap in [('E2 d37 minus d18',e2-heights['E2',18]),
                      ('E2 d6 minus d37',heights['E2',6]-e2),
                      ('Control minus E2 at d37',heights['control',37]-e2)]:
        # Four independently perturbed extrema in a difference of two heights.
        # Allowing even negative perturbed heights gives a conservative enclosure.
        limits=[(gap-4*r, gap+4*r) for r in (stroke,2*stroke)]
        out.append((gap, limits))
        print(label, gap, 'one stroke', limits[0], 'two strokes', limits[1],
              'radius to tie', abs(gap)/4)
    return out

def check_ledger():
    def read(name):
        with (HERE/name).open(encoding='utf8') as fp:
            return list(csv.DictReader(fp))
    queries=json.loads((HERE/'queries.json').read_text(encoding='utf8'))
    hits=read('index.csv')
    counts=collections.Counter(q for row in hits for q in row['queries'].split('|'))
    article_ids=[h for h in hits if h['public_record'].startswith('PMC')]
    archive=read('archive.csv')
    figshare=read('figshare.csv')
    anchors=read('anchors.csv')
    components=read('harvard.csv')
    expected={'I':3,'III A':5}
    if not all([
        counts=={k:v['count'] for k,v in queries.items()},
        len({v['public_record'] for v in hits})==len(hits)==1301,
        len(article_ids)==743,
        sum(v['prior_pmc']=='0' for v in article_ids)==596,
        sum(h['public_record'].startswith('10.') for h in hits)==490,
        len({r['file_doi'] for r in components})==len(components)==12,
        all(r['file_doi'].startswith('10.7910/dvn/ize4oa/') and r['level_checked']=='metadata'
            and r['metadata_url']=='https://api.datacite.org/dois/'+r['file_doi']
            and (r['paper_item']=='Fig 7')==('ERG' in r['file_title'])==(r['endpoint_group']=='ERG')
            for r in components),
        collections.Counter(r['paper_item'] for r in components)==
            {'Fig 1':1,'Fig 5':1,'Fig 7':7,'Fig 8':1,'Table 2':1,'Table 3':1},
        len({v['pmcid'] for v in archive})==41,
        sum(v['path'].endswith('.xml') for v in archive)==28,
        sum(v['path'].endswith('.xml') and v['prior_pmc']=='0' for v in archive)==19,
        len(figshare)==23 and len({v['doi'] for v in figshare})==14,
        {s:sum(int(v['n']) for v in anchors if v['series']==s) for s in expected}==expected,
        all((v['series'],v['endpoint_day']) in [('I','37'),('III A','120')] for v in anchors),
        [v['unit'] for v in anchors[:3]]==list(ROWS[1:]),
        [v['n'] for v in anchors[3:]]==['3','2'],
    ]):
        raise ValueError('Source manifest or categorical totals changed')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf',type=Path)
    parser.add_argument('--write',action='store_true')
    a = parser.parse_args()
    if a.write and not a.pdf:
        parser.error('--write requires --pdf')
    data = extract(a.pdf) if a.pdf else load()
    if a.write:
        (HERE/'traces.csv').write_bytes(render(data).encode('ascii'))
    if data != load():
        raise ValueError('Published trace table does not match extraction.')
    check_ledger()
    results=analyze(data)
    if results!=[(104,[(60,148),(16,192)]),(42,[(-2,86),(-46,130)]),(119,[(75,163),(31,207)])]:
        raise ValueError('Summary changed')
