"""Build the offline lab page using only checked-in files and the standard library."""
from pathlib import Path
import argparse
import base64
import csv
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT/'Explore.html'


def read(path):
    return (ROOT/path).read_text(encoding='utf-8')


def rows(path):
    return csv.DictReader(read(path).splitlines())


def data():
    snap = {}
    for r in rows('thickness/snapshots.csv'):
        if (r['series'], r['week']) != ('Reg-2.3', '12'):
            continue
        key = '/'.join(r[k] for k in ('radius','band_um','deficit_over_uv'))
        snap[key] = [int(r[k]) for k in ('close_min','deficit_min','fundus_plot_min',
                                         'fundus_text_min','min_close_low',
                                         'min_plot_triple','min_text_triple')]
    assert len(snap)==360
    assert snap['2/5/0']==[5,8,10,9,3,3,2]
    dist = {}
    for r in rows('model/placement.csv'):
        key = '/'.join(r[k] for k in ('style','placement','misses'))
        probs = [float(r[f'prob_{i}']) for i in range(8)]
        assert abs(sum(probs)-1) < 1e-7
        assert abs(sum(i*p for i,p in enumerate(probs))-float(r['mean'])) < 1e-7
        dist[key] = [float(r['mean']),float(r['valid_weight']),*probs]
    assert len(dist)==208
    costs = [int(r['changed']) for r in rows('model/costs.csv')
             if (r['case'],r['cut'],r['cap'])==('free','2','1')]
    assert costs==[0,1,2,3,4,5,7,9]
    selected={r['panel']:r['paths'].split('|') for r in rows('source/readings.csv') if r['nominated']=='1'}
    paths={(r['panel'],r['mouse'],r['path']):[int(r[f'w{w}']) for w in range(1,13)] for r in rows('source/paths.csv')}
    bilateral=[[paths[p,f'M{i+1}',selected[p][i]] for p in ('A3a','A2d')] for i in range(6)]
    assert bilateral[0][0][-2:]==[7,6] and bilateral[0][1][-2:]==[4,5]
    return dict(snapshot=snap, distribution=dist, costs=costs, bilateral=bilateral,
                example={k:read(f'{k}/synthetic.csv') for k in ('archive','persistence','intervals','missing')})


def build():
    d = json.dumps(data(),ensure_ascii=True,allow_nan=False,separators=(',',':'))
    segments = [read('webcheck/same-eye.js').strip(),
                "const tables = "+d.replace('<','\\u003c')+";\n"+read('app/main.js').strip().replace('/* REGIONAL */',read('app/region.js').strip())
                .replace('/* MATCH */',read('app/pairing.js').strip())
                .replace('/* WINDOW */',read('app/comparison.js').strip())]
    hashes = []
    scripts = []
    for raw in segments:
        assert '</script' not in raw.lower()
        code = '\n'+raw+'\n'
        sha = base64.b64encode(hashlib.sha256(code.encode()).digest()).decode()
        hashes.append("'sha256-"+sha+"'")
        scripts.append('<script>'+code+'</script>')
    html = (read('app/page.template').replace('@@ARCHIVE@@\n@@GUIDE@@',read('app/records.template'))
            .replace('@@PAIRS@@',read('app/pairing.template'))
            .replace('@@SPATIAL@@',read('app/spatial.template'))
            .replace('@@SCRIPTS@@','\n'.join(scripts))
            .replace('@@HASHES@@',' '.join(hashes)).replace('@@CSS@@',read('app/style.css'))
            .replace('@@REPO@@','https://github.com/beta-cygnus/uveitis-research/blob/main/'))
    assert '@@' not in html and '<script src' not in html
    assert not re.search(r'(?:localStorage|sessionStorage|XMLHttpRequest|sendBeacon|fetch\s*\()',html)
    return html


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true',help='Replace Explore.html')
    args=p.parse_args()
    html=build()
    if args.write:
        OUT.write_text(html,encoding='utf-8',newline='\n')
    if read(OUT)!=html:
        raise SystemExit('Offline page is out of date')
    print(f'Offline page matches all sources, {len(html.encode())} bytes')
