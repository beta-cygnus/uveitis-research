"""Read-only replay of published summaries. --archive additionally verifies public rasters."""
from __future__ import annotations
import argparse
import csv
import hashlib
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
BANDS = 'nihms-1787310-f0006.jpg'


def records(name):
    with (HERE / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def tabulate(rows, name, write):
    formatted = [{k: str(v) for k, v in rec.items()} for rec in rows]
    if write:
        with (HERE / name).open('w', encoding='utf-8', newline='') as stream:
            out = csv.DictWriter(stream, fieldnames=list(formatted[0]), lineterminator='\n')
            out.writeheader()
            out.writerows(formatted)
    if formatted != records(name):
        raise ValueError(f'{name} differs')


def digitization(row):
    lo, ylo, hi, yhi = [float(row[k]) for k in ('low','low_y','high','high_y')]
    scale = (hi-lo)/(ylo-yhi)
    values = [lo+scale*(ylo-float(row['y'+j])) for j in ('8','12')]
    diff = values[1]-values[0]
    ans = {k:row[k] for k in ('panel','model','readout','unit')}
    ans.update(age8=round(values[0],2), age12=round(values[1],2), change=round(diff,2))
    for shift in (2,3,5):
        ans[f'low_{shift}px'] = round(diff-2*shift*scale,2)
        ans[f'high_{shift}px'] = round(diff+2*shift*scale,2)
    return ans


def validate_square(image, x, y, half):
    # Find a red box with an unfilled center near the manual location.
    # Use shape only, independent of error bars and tick values.
    def red(a,b):
        r,g,h = image.getpixel((a,b))
        return min(130,max(0,r-max(g,h)))
    def score(z):
        border = [red(x+i,z+k) for i in range(1-half,half)
                  for k in (-half,half)]
        border += [red(x+k,z+i) for i in range(1-half,half)
                   for k in (-half,half)]
        core = [red(x+i,z+j) for i in range(-1,2) for j in range(-1,2)]
        return st.mean(border)-st.mean(core)
    best = max(range(round(y)-5, round(y)+6), key=score)
    if score(best)<35 or abs(y-best)>2:
        raise ValueError(f'Check marker locator {x},{y}: candidate {best}, score {score(best):.2f}')
    return abs(y-best)


def contrast(image,x,y,radius,offset):
    def strip(j):
        return sum(image.getpixel((i,k)) for i in range(x-2,x+3)
                   for k in range(j-1,j+2)) / 15
    center = max(range(y-radius,y+radius+1), key=lambda j: (strip(j),-abs(j-y)))
    return strip(center)-max(strip(center-offset), strip(center+offset)), abs(center-y)==radius


def profiles(image,row):
    x0,y0 = int(row['x_min']),int(row['y_min'])
    area = [image.getpixel((x,y)) for x in range(x0+20,x0+180)
            for y in range(y0+12,y0+124)]
    q = st.quantiles(area,n=20,method='inclusive')
    spread = q[-1]-q[0]
    assert spread > 0
    for side in ('left','right'):
        x,y = int(row['x_'+side]),int(row['y_'+side])
        out = dict(example=row['example'],day=row['day'],part=side,
                   print_range=round(spread,2))
        for radius,offset in [(6,7),(6,5),(6,9),(12,7)]:
            points = [contrast(image,x+dx,y,radius,offset) for dx in range(-8,9,4)]
            v = st.median(p[0] for p in points)
            out[f'r{radius}_f{offset}'] = round(v,2)
            if offset==7:
                out[f'n_edge_{radius}'] = sum(p[1] for p in points)
                out[f'ratio_{radius}'] = round(v/spread,4)
        yield out


def verify_archive(folder, write):
    from PIL import Image
    files = {row['file']:row['sha256'] for row in records('sources.csv')}
    def load(name,mode):
        p=folder/name
        if hashlib.sha256(p.read_bytes()).hexdigest()!=files[name]:
            raise ValueError(f'Wrong edition of {name}')
        with Image.open(p) as image:
            return image.convert(mode)
    image=load(BANDS,'L')
    rows=[p for row in records('anchors.csv') for p in profiles(image,row)]
    tabulate(rows,'profiles.csv',write)
    dev=[]
    for row in records('symbols.csv'):
        fig=load(f"pone.0072161.g00{row['panel'][0]}.jpg",'RGB')
        dev.extend(validate_square(fig,int(row['x'+j]),float(row['y'+j]),int(row['radius']))
                   for j in ('8','12'))
    print(f'{len(dev)} printed marker centers checked, max vertical offset {max(dev):g} px')


def check():
    changes = records('changes.csv')
    assert len(changes)==8 and len({r['panel'] for r in changes})==8
    for row in changes:
        for radius in (2,3,5):
            assert float(row[f'low_{radius}px']) <= float(row['change']) <= float(row[f'high_{radius}px'])
    ps = records('profiles.csv')
    assert len(ps)==16
    assert {(r['example'],r['day'],r['part']) for r in ps}=={
        (a,d,s) for a in ('A','B') for d in ('0','2','5','21') for s in ('left','right')}
    for row in ps:
        for k in ('6','12'):
            assert 0<=int(row['n_edge_'+k])<=5
            assert abs(float(row['r'+k+'_f7'])/float(row['print_range'])-float(row['ratio_'+k]))<.001
    for side in ('left','right'):
        a={r['day']:r for r in ps if r['example']=='A' and r['part']==side}
        print('A day 21 minus 2, '+side, {k:round(float(a['21'][k])-float(a['2'][k]),4)
               for k in ('r6_f7','r6_f5','r6_f9','ratio_6','r12_f7')})


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,help='Directory with the five public JPEGs')
    p.add_argument('--write',action='store_true',help='Regenerate numeric tables')
    args=p.parse_args()
    if args.write and not args.archive:
        p.error('--write needs --archive')
    if args.archive:
        verify_archive(args.archive,args.write)
    tabulate([digitization(row) for row in records('symbols.csv')],'changes.csv',args.write)
    check()
    print('Verified 8 group contrasts and 16 panel sides. No eye-level joins.')


if __name__=='__main__':
    main()
