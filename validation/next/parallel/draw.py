"""Build or verify the project dependency figure. Standard library only."""
import csv
import json
from argparse import ArgumentParser
from collections import Counter
from html import escape
from pathlib import Path
from statistics import median
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FILE = ROOT / 'SameEye.svg'


def rows(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def graph():
    tasks = {r['id']:r for r in rows(ROOT/'tasks.csv')}
    keys = {f'N{i:02}' for i in range(1, 21)}
    done = Counter(tasks[x]['status'] for x in keys)
    assert all(tasks[f'Q{i}']['status']=='external' for i in range(1,4))
    links = sorted((a,b) for b in keys for a in tasks[b]['requires'].split())
    runs = rows(HERE/'runs.csv')
    plan = json.loads((HERE/'prediction.json').read_text(encoding='ascii'))
    def speed(mode):
        def time(p):
            return median(int(r['total_ns']) for r in runs if r['mode']==mode
                          and int(r['workers'])==p)
        return time(1)/time(4)
    assert len(links)==34 and len({r['exact_sha256'] for r in runs})==1
    latest = max(tasks[k]['last_status_recorded_utc'] for k in keys)[:16]
    ink, sub, muted = '#122f45','#375767','#53727e'
    colors = {'done':('#e1f3ed','#0a6153','#acd8c8','DONE'),
              'active':('#e0edff','#124e9b','#6395d9','ACTIVE'),
              'planned':('#f6f8fb','#445e74','#c3d1db','NEXT')}
    doc = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1240" '
           'viewBox="0 0 1600 1240" role="img" aria-labelledby="title desc">',
           '<title id="title">Bristol same-eye research dependencies</title>',
           '<desc id="desc">Arrows link prerequisites to tasks. The public research '
           'release and three external validation questions have separate conditions.</desc>',
           '<style>text{font-family:"Segoe UI",Arial,sans-serif}</style>',
           '<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" '
           'refY="3" orient="auto"><path d="M0 0 L6 3 0 6 Z" fill="#6c8a99"/></marker></defs>']
    def rect(x,y,w,h,fill,rad=0,border='none'):
        doc.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}" fill="{fill}" stroke="{border}"/>')
    def text(x,y,s,sz=18,wt=400,col=ink,anchor='start'):
        doc.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{wt}" fill="{col}" text-anchor="{anchor}">{escape(s)}</text>')
    rect(0,0,1600,1240,'#ffffff')
    rect(0,0,1600,150,ink)
    text(42,39,'BRISTOL   /   PRECLINICAL UVEITIS     •     INDEPENDENT PROJECT',17,600,'#93dfce')
    text(42,85,'Which eyes can we follow across visits?',40,650,'#ffffff')
    text(43,122,'Arrows show prerequisites. Dashed routes mark reused data and code. W7 is the prior mouse study.',19,400,'#d1e3ea')
    text(1554,45,latest+' UTC',18,500,'#d1e3ea','end')
    text(1554,86,f'{done["done"]} / 20 complete',32,650,'#ffffff','end')
    text(1554,121,f'{done["active"]} active    ·    {done["planned"]} planned    ·    3 external questions open',18,500,'#d1e3ea','end')
    # y denotes the center of the node. Separate forks from joins.
    pos = {'W7':(42,439,183),'N01':(42,563,183),
           'N11':(886,562,218),'N12':(1144,306,198),
           'N13':(1144,917,198),'N14':(1382,562,176)}
    line = (2,3,4,5,6,19,15,16,17,7)
    for i,k in enumerate(line):
        pos[f'N{k:02}']=(270,206+79*i,248)
    for k,i in [(8,3),(9,4),(20,5),(18,7),(10,9)]:
        pos[f'N{k:02}']=(566,206+79*i,270)
    label = {'W7':'Mouse study',1:'Fix questions',2:'Prioritize Shayan',3:'Check two deposits',4:'Check Zhang overlap',
             5:'Find paired records',6:'Test OCT selection',7:'Read rat repeats',8:'Remove eye identifiers',
             9:'Verify selection bounds',10:'Simulate b-wave drops',11:'Cross-check results',
             12:'Reassess impact',13:'Verify speedup',14:'Publish kit',15:'Check tissue links',
             16:'Match minipig eyes',17:'Audit trace markers',18:'Model changes in light',
             19:'Trace four EAU eyes',20:'Test detection changes'}
    extra = {('N07','N08'),('N16','N08'),('N17','N08'),('N18','N13')}
    assert extra <= set(links)
    for a,b in sorted(links, key=lambda l:l in extra):
        x,y,w = pos[a]
        u,v,_ = pos[b]
        style = 'stroke="#6c8a99"'
        if (a,b) in extra:
            style = 'stroke="#7650a5" stroke-dasharray="5 3"'
            if b=='N08':
                d=f'M{x+w} {y-17} H532 V{v+17} H{u-3}'
            else:
                d=f'M{x+w} {y+17} H846 V{v-17} H{u-3}'
        elif a=='W7':
            d=f'M{x+w//2} {y+32} V{v-35}'
        else:
            if a=='N01': fork=246
            elif b=='N12': fork=1119
            elif b=='N11': fork=861
            elif b=='N18': fork=542
            elif b=='N14': fork=1361
            else: fork=(x+w+u)//2
            assert x+w<fork<u
            d=f'M{x+w} {y} H{fork} V{v} H{u-3}'
        doc.append(f'<g data-from="{a}" data-to="{b}"><title>{a} → {b}</title><path d="{d}" fill="none" {style} stroke-width="2.2" marker-end="url(#arrow)"/></g>')
    for k,(x,y,w) in pos.items():
        state = tasks[k]['status']
        fill,tone,bd,tag = colors[state]
        doc.append(f'<g data-task="{k}" data-status="{state}"><title>{escape(tasks[k]["title"])}</title>')
        rect(x,y-32,w,64,fill,10,bd)
        text(x+13,y-7,k+'   /   '+tag,14,700,tone)
        text(x+13,y+18,label[k if k=='W7' else int(k[1:])],18,600)
        doc.append('</g>')
    rect(40,983,1520,120,'#f2f6f9',14)
    for x,name,result,detail in (
        (61,'DEPENDENCIES','7 stages with 4 workers','20 equal tasks  ·  2.86× over serial'),
        (467,'AMDAHL LIMIT',f'{plan["ideal"]["4"]:.2f}× ideal',f'{100*plan["serial_fraction"]:.2f}% serial  ·  no overhead'),
        (821,'MEASURED  /  FRESH',f'{speed("fresh"):.2f}× faster','4 workers  ·  660 settings'),
        (1187,'MEASURED  /  REUSED',f'{speed("reused"):.2f}× faster','4 workers  ·  identical output')):
        text(x,1013,name,16,650,muted)
        text(x,1052,result,25,650,ink)
        text(x,1082,detail,18,400,sub)
    text(42,1143,'EXTERNAL VALIDATION    /    ALL THREE STILL OPEN',17,700,'#935511')
    for x,q,msg in [(42,1,'Linked inflammation and injury'),(555,2,'Comparable visibility and fields'),(1067,3,'Linked quality-checked ERGs')]:
        text(x,1181,f'Q{q}   {msg}',21,600,ink)
    text(42,1217,'The measured times cover one numerical simulation. The scheduling bound assumes equal durations and interchangeable workers.',17,400,sub)
    doc.append('</svg>')
    out = '\n'.join(doc)+'\n'
    el = ET.fromstring(out)
    assert sorted((e.get('data-from'),e.get('data-to')) for e in el if e.get('data-from'))==links
    assert set(pos)==keys|{'W7'}
    return out


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--write',action='store_true')
    if p.parse_args().write:
        FILE.write_text(graph(),encoding='utf8',newline='\n')
    assert FILE.read_text(encoding='utf8')==graph()
    print('PASS diagram, 20 current tasks, 34 arrows including W7, 3 separate evidence questions')
