"""Replay metadata screening using local public XML. No downloads."""
import csv
import hashlib
import re
from pathlib import Path
from collections import Counter
from argparse import ArgumentParser
from xml.etree import ElementTree as ET
from urllib.parse import parse_qs, urlparse

HERE=Path(__file__).resolve().parent


def read(f):
    with (HERE/f).open(encoding='utf8',newline='') as stream:
        return list(csv.DictReader(stream))


def metrics(doc):
    """Heuristic counts for triage. They do not establish linked outcomes."""
    def txt(node):
        return ' '.join(''.join(node.itertext()).split()) if node is not None else ''
    out={}
    tables=list(doc.findall('.//table-wrap'))
    figures=[txt(x) for x in doc.findall('.//fig/caption')]
    simple=[txt(n) for n in doc.findall('.//body//p') if n.find('fig') is None]
    img=sum(t.find('.//graphic') is not None and t.find('.//table') is None for t in tables)
    out['tables']=len(tables);out['graphic_tables']=img
    printed=[]
    for t in tables:
        labeltext=txt(t.find('label'))+' '+txt(t.find('caption'))
        cells=' '.join(' '.join(txt(td) for td in tr[:2])[:63] for tr in t.findall('.//tr')[:85])
        printed.append(labeltext+' '+cells)
    labels=r'\b(?:animal|rat|eye|rabbit|cat|dog|pig|sheep|monkey|mouse|equine|horse|macaque|EAU|OD|OS|case|subject|beagle|eyes?)\s*[:#.]?\s*(?:\d+|[AaBb]\d|ID|No\.|number|identifier)\b|\b(?:left (?:and |or )?right|right (?:and |or )?left|right eye|left eye|OD OS|OS OD|OD/OS|individual (?:eye|animal|rabbit|mouse|rat)|same (?:eye|animal|mouse|rabbit)|personal identification|subject ID)\b'
    serial=r'\b(?:d(?:ay)?\.?\s*\d+|w(?:eek|k)?\.?\s*\d+|months?\s*\d+|baseline|over time|longitudinal|different time points|serial (?:changes|measurements|images)|before and after|onset|time[- ]course)\b'
    clinical=r'\b(?:ocular|intraocular|photoreceptor loss|tissue damage|retinal (?:damage|atrophy|injury|lesions|structural|folds|thinning|degeneration|pathology|detachment)|vitreous (?:inflammation|opacity|score|cells|haze)|vitritis|vitreal|opacity|media opacity|outer retinal|vitreous cell|uveitis|anterior chamber cell|fundus grade|OCT score|fundus score|haze)\b'
    vis=r'\b(?:image clarity|ungradable|gradable|unreadable|unassessable|media opacities|cannot be seen|grading was not possible|no view|could not be visualized|fundus visibility|clinical score|masked graders|reliably graded|sufficient quality|field visibility)\b'
    T=[t for t in printed if re.search(labels,t,re.I)]
    F=[t for t in figures if re.search(labels,t,re.I)]
    out['label_hits']=len(T)
    out['figure_hits']=len(F)
    out['visits']=sum(bool(re.search(serial,t,re.I)) for t in printed+figures)
    out['clinical']=sum(bool(re.search(clinical,t,re.I)) for t in printed+figures)
    out['notes']=sum(bool(re.search(vis,t,re.I)) for t in simple)
    return out


def main():
    p=ArgumentParser()
    p.add_argument('--xml',type=Path,nargs='+',help='Folders containing hit-named XML, e.g. E391.xml')
    a=p.parse_args()
    queries=read('queries.csv')
    idx=read('index.csv')
    captions=read('captions.csv')
    by_id={r['hit']:r['record'] for r in idx}
    assert len(idx)==len(by_id)==len(set(by_id.values()))==703
    assert len(captions)==len({r['hit'] for r in captions})==358
    prev={r['public_record'].lower() for r in read('../../../ledger/index.csv')}
    for r in idx:
        assert (r['record'].lower() in prev)==(r['prior_ledger']=='1')
    assert len(queries)==6
    for r in queries:
        n=int(r['records'])
        assert n==sum(r['name'] in row['queries'].split() for row in idx)
        assert parse_qs(urlparse(r['url']).query)['query'][0].strip()
    for r in read('deposits.csv'):
        assert r['record']==by_id[r['hit']]
    assert Counter(r['status'] for r in captions)=={'epmc':211,'nih':37,'metadata_only':110}
    for r in captions:
        assert by_id[r['hit']]==r['pmcid']
        if r['status']=='metadata_only':
            assert not r['tables']
            continue
        assert re.fullmatch('[a-f0-9]{64}',r['sha256'])
        if a.xml:
            f=next(x/(r['hit']+'.xml') for x in a.xml if (x/(r['hit']+'.xml')).exists())
            data=f.read_bytes()
            assert hashlib.sha256(data).hexdigest()==r['sha256']
            for k,v in metrics(ET.fromstring(data)).items():
                assert r[k]==str(v),(r['hit'],k)
    assert sum(int(r['tables'] or 0) for r in captions)==316
    assert sum(int(r['graphic_tables'] or 0) for r in captions)==28
    print('PASS 703 identifiers, 358 PMC records, 248 XML reads, 316 table elements')


if __name__=='__main__':
    main()
