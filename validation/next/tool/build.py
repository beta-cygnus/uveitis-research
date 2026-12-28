"""Build and verify a single offline explorer with no remote dependencies."""
from argparse import ArgumentParser
import base64
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
OUT = SRC.parents[1]/'SameEye.html'


def read(name, columns='', where=None):
    with (SRC/name).open(encoding='utf8',newline='') as f:
        data = list(csv.DictReader(f))
    if where:
        data = [r for r in data if where(r)]
    if columns:
        data = [{k:r[k] for k in columns.split()} for r in data]
    return data


def inputs():
    omissions = read('selection/omissions.csv',
        'series reading pixels band_um weeks loss_uv in_band_min in_band_max persistent_min persistent_max skipped_min skipped_max one_link_lost_min guaranteed_one_uv')
    assert len(omissions)==480
    flags = read('repeat/flags.csv',where=lambda r:r['wave']=='DA10_b' and r['source']=='ranks' and r['rule']=='screen')
    assert len(flags)==6
    obs = read('eyes/observations.csv')
    assert len(obs)==8
    counts = read('planes/counts.csv')
    assert len(counts)==52
    ids = sorted({r['animal'] for r in read('pig/smooth/ranges.csv')})
    keys = {(r['animal'],int(r['step']),r['visit']):r for r in read('pig/printed.csv')
            if r['adapt']=='DA' and r['eye']=='OD' and r['animal'] in ids}
    assert len(ids)==11 and len(keys)==11*6*2
    profiles = {a:[[float(keys[a,i,v][w+'_uv']) for v in ('base','later') for w in ('a','b')]
                   for i in range(3,7)] for a in ids}
    sample = (SRC/'pilot/synthetic.csv').read_text(encoding='ascii')
    blank = (SRC/'pilot/blank.csv').read_text(encoding='ascii')
    assert sample.startswith(blank) and all(row.startswith("FICTION_ONLY,") for row in sample.splitlines()[1:])
    return dict(example=sample,blank=blank,omissions=omissions, flags=flags, obs=obs, counts=counts, profiles=profiles)


def content():
    def text(name):
        return (HERE/name).read_text(encoding='utf8').strip()
    # Only the small scalar catalogue is embedded. No imported executable text.
    csvs = inputs()
    for k in ('omissions','flags','obs','counts'):
        table = csvs[k]
        fields = list(table[0])
        csvs[k] = [fields,[[row[f] for f in fields] for row in table]]
    data = json.dumps(csvs,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    body = '\n'.join([text(f) for f in ('curves.js','bounds.js','spatial.js','../pilot/review.js')] +
                     ['const DATA='+data+';', text('app.js')])
    assert '</script' not in body.lower()
    digest = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
    html = text('page.html')
    for k,v in [('CSS',text('style.css')),('SCRIPT',body),('HASH',digest)]:
        key = '__'+k+'__'
        assert html.count(key)==1
        html = html.replace(key,v)
    assert len(html.encode())<320000 and html.count('<script')==1
    return html+'\n'


if __name__=='__main__':
    p = ArgumentParser()
    p.add_argument('--write',action='store_true')
    page = content()
    if p.parse_args().write:
        OUT.write_text(page,encoding='utf8',newline='\n')
    assert OUT.read_text(encoding='utf8')==page
    print('PASS offline explorer built from 480 selection settings, 4 EAU eyes, '
          '25 rat repeats, 11 ERG profiles and 26 paired Bristol volumes.')
