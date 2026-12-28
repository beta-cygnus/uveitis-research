"""Generate or check Leads.svg from the L tasks, their dependencies and the profile log."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from hashlib import sha256
from html import escape
from itertools import permutations
import json
from pathlib import Path
from statistics import median
import xml.etree.ElementTree as ET


INK, MUTED, TEAL, AMBER = '#123246', '#405d70', '#006959', '#854507'
PALETTE = {
    'done': ('#e3f4ef', '#91c5b8', TEAL),
    'active': ('#e4f0ff', '#90b8e4', '#12559e'),
    'planned': ('#ffffff', '#a3b6c1', MUTED),
    'external': ('#fff6e7', '#e3c38d', AMBER),
}
LEADS = {f'L{i:02}' for i in range(1,17)}
QUESTIONS = {'Q1', 'Q2', 'Q3'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ledger(root):
    with (root / 'tasks.csv').open(encoding='utf-8-sig', newline='') as f:
        records = list(csv.DictReader(f))
    tasks = {row['id']: row for row in records}
    require(len(tasks) == len(records), 'Duplicate task')
    require({k for k in tasks if k.startswith('L')} == LEADS, 'Review the layout for changed tasks')
    require({k for k in tasks if tasks[k]['status']=='external'} == QUESTIONS, 'Review external questions')
    require(tasks['Z8']['status']=='done', 'Earlier release must be complete')
    for k in LEADS:
        status = tasks[k]['status']
        require(status in ('done', 'active', 'planned'), 'Unexpected task status')
        parents = tasks[k]['requires'].split()
        require(len(set(parents)) == len(parents), 'Duplicate dependency')
        if status in ('active', 'done'):
            require(all(tasks[p]['status']=='done' for p in parents), 'Unfinished prerequisite')
    return tasks


def trial(root):
    raw = json.loads((root / 'validation/profiles/parallel/times.json').read_text(encoding='utf-8'))
    pin = raw.pop('digest')
    require(sha256(json.dumps(raw, sort_keys=True, separators=(',', ':')).encode()).hexdigest() == pin,
            'Profile timing log changed')
    rows = raw['runs']
    require(raw['protocol']=='profiles-1' and
            [r['workers'] for r in rows] == [n for p in permutations((1,2,4)) for n in p] and
            len({r['result_sha256'] for r in rows})==1, 'Unexpected profile trial')
    t = [median(r['elapsed_ns'] for r in rows if r['workers']==n)/1e6 for n in (1,2,4)]
    f = 2*t[1]/t[0]-1
    forecast = t[0]*(f + (1-f)/4)
    error = abs(forecast-t[2])/t[2]
    require(f>1 and forecast>t[2] and error>0.1, 'Review forecast interpretation')
    return t, f, forecast, error


def draw(root):
    tasks = ledger(root)
    times, f, forecast, error = trial(root)
    counts = Counter(tasks[k]['status'] for k in LEADS)
    latest = max(datetime.fromisoformat(tasks[k]['last_status_recorded_utc']) for k in LEADS)
    summary = (f"{counts['done']} of 16 complete     /     {counts['active']} active     /     "
               f"{counts['planned']} planned")
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1540" height="1120" viewBox="0 0 1540 1120" '
        'role="img" aria-labelledby="title desc" font-family="Arial, sans-serif">',
        '<title id="title">Bristol uveitis research tasks and evidence still needed</title>',
        f'<desc id="desc">{summary}. Arrows point from prerequisites to dependent tasks. '
        'The prior release Z8 enables five evidence checks and the external test plan. '
        'L06 enables six further tasks. L11 combines five source checks and L13. '
        'L12 needs L07, L08, L09, L10, L11, L15 and L16. Three external questions remain open. '
        'The four-worker forecast missed its tolerance.</desc>',
        '<defs><marker id="tip" viewBox="0 0 10 10" markerWidth="6" markerHeight="6" refX="9" refY="5" '
        'orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="#547486"/></marker></defs>',
        '<rect width="1540" height="1120" fill="white"/>',
    ]
    add = svg.append

    def text(x, y, content, size=18, color=INK, bold=False, align='start', spacing=0):
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
            f'fill="{color}" text-anchor="{align}" letter-spacing="{spacing}">{escape(content)}</text>')

    def rect(x, y, w, h, fill, stroke='none', radius=10):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')

    def edge(src, dst, route):
        add(f'<g data-from="{src}" data-to="{dst}"><path d="{route}" fill="none" stroke="#547486" '
            'stroke-width="2.3" stroke-linejoin="round" marker-end="url(#tip)"/></g>')

    def node(key, x, y, w, h, label, second='', wide=False):
        row = tasks[key]
        status = row['status']
        fill, stroke, color = PALETTE[status]
        detail = row['title'] + ' · ' + row['exit_condition'] + ' Requires ' + row['requires']
        add(f'<g id="{key}" data-status="{status}" data-requires="{escape(row["requires"])}">'
            f'<title>{escape(detail)}</title>')
        rect(x, y, w, h, fill, stroke)
        tag = key + '  /  ' + status.upper()
        if wide:
            baseline = y+h//2+6
            text(x+19, baseline, tag, 16, color, True, spacing=0.7)
            text(x+202, baseline+1, label, 22, INK, True)
            text(x+w-20, baseline, second, 18, MUTED, align='end')
        elif status == 'external':
            text(x+18, y+29, tag, 15, color, True, spacing=0.6)
            text(x+18, y+58, label, 21, INK, True)
            text(x+18, y+83, second, 17, MUTED)
        else:
            text(x+w//2, y+25, tag, 14, color, True, 'middle', 0.5)
            text(x+w//2, y+52, label, 19, INK, True, 'middle')
            if second:
                text(x+w//2, y+77, second, 17, MUTED, False, 'middle')
        add('</g>')

    text(46, 39, 'BRISTOL    /    SAME-EYE UVEITIS', 17, TEAL, True, spacing=1.8)
    text(1494, 39, latest.strftime('%Y-%m-%d   %H:%M UTC'), 16, MUTED, True, 'end', 1.1)
    text(45, 87, 'External evidence and ERG profile checks', 41, INK, True)
    text(46, 125, summary, 21, TEAL, True)
    text(1494, 125, 'Arrows show prerequisites.  Each task shows its current status.', 18, MUTED, align='end')

    # The prior release, the model and the final publication span multiple columns.
    # Six starts feed two branches. Distinct orthogonal routes keep the joins visible.
    centers = [126+184*i for i in range(8)]
    studies = [('L02','Shayan'), ('L03','Zhang'), ('L04','Crabtree'),
               ('L05','Harvard'), ('L14','Primate series')]
    downstream = [
        ('L07','Predict peaks','Held-out test'), ('L08','Simulate','Joint outcomes'),
        ('L09','Review tool','Offline example'), ('L16','Link records','Local archive'),
        ('L10','Check results','Second solver'), ('L15','Time the test','1, 2, 4 workers'),
        ('L13','Vary inputs','Across units'), ('L11','Assess gaps','Source overlap'),
    ]
    edge('Z8','L01','M310 202 V233')
    edge('L01','L06','M310 307 V388')
    for i,(key, _) in enumerate(studies):
        x = centers[i+3]
        edge('Z8', key, f'M{x} 202 V233')
        edge(key, 'L11', f'M{x} 307 V{380-14*i} H{1358+28*i} V487')
    for x,(key, _, _) in zip(centers, downstream):
        if key not in ('L15','L11'):
            edge('L06', key, f'M{x} 455 V487')
        if key != 'L13':
            edge(key, 'L12', f'M{x} 591 V624')
    edge('L10','L15','M942 540 H963')
    edge('L13','L11','M1310 540 H1331')
    node('Z8', 46,150,1448,52,'Prior release verified','Starting point outside the 16 new tasks',True)
    node('L01',46,236,528,71,'Set the external tests')
    for i,(key,label) in enumerate(studies):
        node(key, centers[i+3]-80,236,160,71,label)
    node('L06',46,391,1264,64,'Model the response','Separate effective input from vertical response scale',True)
    for x, args in zip(centers, downstream):
        node(args[0],x-80,490,160,101,*args[1:])
    node('L12',46,627,1448,58,'Verify and publish','Requires L07, L08, L09, L10, L11, L15 and L16',True)

    text(46,734,'Three questions still need independent records',26,AMBER,True)
    text(1494,734,'Completing a calculation cannot supply a missing observation.',18,MUTED,align='end')
    questions = [
        ('Q1','Same eye and interval','Separate inflammation and injury at both visits.'),
        ('Q2','Comparable visibility','Confirm the field and obtain masked rereads.'),
        ('Q3','Retinal function','Match absolute ERG peaks and trace quality.'),
    ]
    for i, (key, label, note) in enumerate(questions):
        node(key,46+492*i,754,464,103,label,note)

    rect(46,882,1448,206,'#f0f5f7')
    text(68,915,'L15    /    ONE PYTHON VERIFICATION BATCH',16,TEAL,True,spacing=1.1)
    text(68,943,'Median elapsed time including worker startup',19,INK,True)
    for i,(n,t) in enumerate(zip((1,2,4),times)):
        y = 976+i*39
        width = round(t/max(times)*396, 2)
        text(68,y,f'{n} worker'+('s' if n>1 else ''),18,MUTED)
        rect(178,y-16,width,18,TEAL if n==4 else '#55788c',radius=3)
        text(600,y,f'{t:.1f} ms',18,INK,True)
    rect(730,906,1.5,156,'#c6d6dc',radius=0)
    text(766,920,'Amdahl forecast missed the 10% tolerance',23,INK,True)
    text(766,956,f'Four workers took {times[2]:.1f} ms. The forecast was {forecast:.1f} ms, {error:.1%} too high.',19)
    text(766,988,f'The one- and two-worker fit gave f = {f:.3f}, outside the range 0 to 1.',18,MUTED)
    text(766,1023,'All 18 runs agreed on 240 scenarios from five rabbits’ recorded peaks.',18,MUTED)
    text(766,1055,'The timing trial excluded literature searches.',18,MUTED)
    add('</svg>')
    result = '\n'.join(svg)+'\n'
    xml = ET.fromstring(result)
    edges = [(g.get('data-from'),g.get('data-to')) for g in xml.findall('.//*[@data-from]')]
    expected = [(p,k) for k in LEADS for p in tasks[k]['requires'].split()]
    require(Counter(edges) == Counter(expected), 'Prerequisites changed. Revise the routes.')
    nodes = [g.get('id') for g in xml.findall('.//*[@data-status]')]
    require(Counter(nodes) == Counter(LEADS | QUESTIONS | {'Z8'}), 'Missing or repeated node')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--svg', type=Path, help='Default Leads.svg at the repository root')
    parser.add_argument('--write', action='store_true', help='Regenerate instead of checking')
    args = parser.parse_args()
    file = args.svg or args.root / 'Leads.svg'
    result = draw(args.root)
    if args.write:
        file.write_text(result, encoding='utf-8', newline='\n')
    require(file.read_text(encoding='utf-8') == result, 'Leads.svg is stale. Run with --write.')
    print('Leads.svg matches 16 tasks, 27 prerequisites, 3 external questions and the batch trial.')


if __name__ == '__main__':
    main()
