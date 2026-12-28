"""Optional local-file authentication and independent native reads. No downloading."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
from statistics import median
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
P = "13287_2021_2395_"
FILES = {
    'PMC8314642.1.xml': '7e77d88e8f90244aa6dc3a160a2ab14b29c46c144c3e4238fe97b8caf951b99b',
    P+'MOESM1_ESM.docx': '94274f9c245db8d635a184e869780df2ee91b0c5ba992251d19f57ba925be709',
    'PMC8314642.1.pdf': '76cc56461b148a7346f326ce48de3d2d55d496e43b25c860548f55ba1f47d6fc',
    P+'Fig3_HTML.jpg': '863f5481ddfad941f8a88d5fe2c5668146463d565a9d7d0c400b73ccdb70ca8f'
}
PLOTS = (
    ('A','index',387,735,(118,513,905,1300)),
    ('A','fellow',805,1153,(118,513,905,1300)),
    ('B','index',1604,1996,(120,508,899,1298)),
    ('B','fellow',2053,2445,(119,508,901,1298)),
)
CHANNELS = ('DA0.01','DA10','LA5','LA5_30Hz')


def check(value, reason):
    if not value:
        raise ValueError(reason)


def csv_check(name, rows, write):
    out = StringIO()
    csv.writer(out,lineterminator='\n').writerows(rows)
    path = HERE/name
    if write:
        path.write_text(out.getvalue(), encoding='utf8', newline='\n')
    check(path.read_text(encoding='utf8')==out.getvalue(),name+' differs')


def eye_rows(article, supplement):
    def xml_text(n):
        return ' '.join(''.join(n.itertext()).split())
    root = ET.parse(article)
    block = xml_text(root.find('.//body'))
    for key in ('Case numbers #8 and #14', 'the left eye, making a total of 14 eyes',
                'case #4 died on day 14', 'lens opacification/cataract', 'day 28 after surgery',
                'top to bottom, represent the cases from A1 to A5, B1 to B5',
                'generalized ERG attenuation (case ID #12, Fig. 3B5)',
                'none of the other four cases showed significant changes in ERG'):
        check(key in block, 'Review main article anchors')
    primary = {}
    for tr in root.findall('.//table-wrap[@id="Tab1"]//tbody/tr'):
        cols = [xml_text(n) for n in tr.findall('td')]
        primary[int(cols[0].lstrip('#'))] = cols
    with ZipFile(supplement) as archive:
        document = ET.fromstring(archive.read('word/document.xml'))
    def doc_text(n):
        return ' '.join(''.join(a.text or '' for a in n.findall('.//{*}t')).split())
    table = document.findall('.//{*}tbl')[1]
    header, *cases = [[doc_text(cell) for cell in tr.findall('{*}tc')] for tr in table.findall('{*}tr')]
    check(len(cases)==10 and 'Fovea atrophy' in header[7] and 'Vascular leak' in header[4]
          and 'inflammation' in header[2], 'Review supplementary table')
    yield 'case_id,group,index_side,other_operated,blur_d5,clear_since_day,leak_d28,atrophy_d28,scar_if_no_atrophy,onl_d28,fig3_key,lens_opacity_mentioned'.split(',')
    for case in cases:
        num = int(case[1][1:])
        row = primary[num]
        check(row[2]=='Yes' and row[3]=='Yes', 'Validate follow-up')
        group = {'Favorable':'A','Unfavorable':'B'}[row[-1].split()[0]]
        check(case[0].endswith('vorable') or num==13, 'Group label')
        blur = int('blur' in case[2])
        clear = 14 if blur else 5
        check('clear since' in case[2] and case[2].endswith(str(clear)), 'Review clarity')
        check(case[4] in ('Yes','No') and case[7].startswith(('Yes','No')), 'Review findings')
        atrophy = int(case[7].startswith('Yes'))
        scar = '' if atrophy else ('tiny' if 'tiny scar' in case[7] else 'none')
        onl = next(k for s,k in [('slightly','slight'),('maintained','maintained'),
                    ('obvious','marked'),('very thin','marked')] if s in case[8])
        yield [num,group,('L' if num==8 else 'R'),int(num==8),blur,clear,int(case[4]=='Yes'),
               atrophy,scar,onl,('B5' if num==12 else ''),('yes' if num==12 else '')]


def centers(pixels,x,y0,y1,threshold):
    groups = []
    start = None
    for y in range(y0,y1):
        if pixels[x,y] < threshold:
            if start is None:
                start = y
        elif start is not None:
            groups.append((start+y-1)/2)
            start = None
    if start is not None:
        groups.append((start+y1-1)/2)
    return groups


def extract(image,cut):
    """Zero-based coordinates. Horizontal offsets from frame left, inclusive."""
    pix = image.load()
    for group,role,top,bottom,origins in PLOTS:
        for k,left in enumerate(origins):
            ticks = centers(pix,left-4,top-6,bottom+6,170)
            check(len(ticks)==7 and max(b-a for a,b in zip(ticks,ticks[1:])) /
                  min(b-a for a,b in zip(ticks,ticks[1:]))<1.06, 'Vertical axis tick spacing')
            cols = [centers(pix,x,top,bottom-2,cut) for x in range(left+6,left+286)]
            check(all(len(c)==5 for c in cols), 'Merged or missing row')
            for i,curve in enumerate(zip(*cols),1):
                if k==0:
                    baseline = median(curve[:19])
                    initial_x = ''
                else:
                    lo,hi = ((0,0),(9,58),(14,57),(106,154))[k]
                    initial_x = max(range(lo,hi+1),key=lambda j:curve[j-6])
                    baseline = curve[initial_x-6]
                    initial_x += left
                lo,hi = ((55,170),(62,170),(58,130),(156,210))[k]
                peak_x = min(range(lo,hi+1),key=lambda j:curve[j-6])
                peak = curve[peak_x-6]
                check(baseline>peak, 'Nonpositive excursion')
                yield [group+str(i),CHANNELS[k],role,left,ticks[0],ticks[-1],
                       initial_x,float(baseline),left+peak_x,float(peak)]


def jpeg_excursions(image,cut):
    # Separate raster and bottom-edge read for the single named B5 row.
    pix = image.load()
    for k,left in enumerate((48,203,359,518)):
        for role,end in (('index',794),('fellow',973)):
            def point(t):
                return max(y for y in range(end-89,end) if pix[left+t,y]<cut)
            def smoothed(t):
                return median(point(i) for i in range(t-1,t+2))
            a,b = ((4,11),(5,24),(5,24),(42,63))[k]
            c,d = ((24,65),(25,70),(25,54),(63,88))[k]
            low = (median if k==0 else max)(smoothed(z) for z in range(a,b))
            top = min(smoothed(z) for z in range(c,d))
            yield [CHANNELS[k],role,cut,low,top]


def main(folder,write=False):
    from pypdf import PdfReader
    from PIL import Image
    for name,digest in FILES.items():
        check(sha256((folder/name).read_bytes()).hexdigest()==digest, 'Use exact public source version '+name)
    csv_check('eyes.csv',eye_rows(folder/'PMC8314642.1.xml',folder/(P+'MOESM1_ESM.docx')),write)
    img = PdfReader(folder/'PMC8314642.1.pdf').pages[6].images[0].image.convert('L')
    check(img.size==(1609,2485), 'Wrong native frame')
    base = list(extract(img,145))
    check(len(base)==80,'Coverage')
    delta = 0
    for threshold in (80,220):
        for actual,new in zip(base,extract(img,threshold),strict=True):
            delta=max(delta,abs(actual[7]-new[7]),abs(actual[9]-new[9]))
    check(delta <= 2, 'Large threshold shift')
    csv_check('marks.csv',[['row','channel','role','frame_x','tick_top','tick_bottom',
                          'start_x','start_y','peak_x','peak_y'], *base],write)
    jpg = Image.open(folder/(P+'Fig3_HTML.jpg')).convert('L')
    check(jpg.size==(642,992), 'Different web image dimensions')
    web = [entry for cut in (174,190,205,226) for entry in jpeg_excursions(jpg,cut)]
    csv_check('web.csv',[['channel','role','threshold','start_y','peak_y'],*web],write)
    print('PASS 4 hashes, 10 S2 eyes, 80 PDF curves, 32 JPEG excursions. '
          f'Largest ordinate shift under PDF threshold changes = {delta:g} px.')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--write',action='store_true',help='Regenerate derived source tables')
    args = cli.parse_args()
    main(args.folder,args.write)
