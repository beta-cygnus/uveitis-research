"""Replay aggregate image-quality cross-tabulations. No identifiers are printed or written."""
import argparse
import csv
import hashlib
import io
import zipfile
from pathlib import Path

BASE=Path(__file__).resolve().parent
BOOKS={
    'Ground Truth.xlsx':'03cf851ca8ae1664da28e45190f86e097182de846001a272b14ec25325c3771a',
    'Individual Quality Assessment.xlsx':'398a9f86bf0869e8d0bcb5663f92d7c7ea628e37da0c5257a40478eef33b5bcb'
}
LABELS=('field','contrast','illumination','artifacts','overall')
SCREENS=('expert','reader1','reader2','reader3','vote')
N=100


def require(condition):
    if not condition:
        raise ValueError('Unexpected version, schema or counts')


def labels(content):
    """Accept only the two checksummed quality workbooks. Never save a row or image key."""
    import openpyxl
    sheets=[]
    for name,num in zip(BOOKS,(1,3)):
        data=content[name]
        require(hashlib.sha256(data).hexdigest()==BOOKS[name])
        wb=openpyxl.load_workbook(io.BytesIO(data),read_only=True,data_only=True)
        require(len(wb.worksheets)==num)
        for sheet in wb:
            rows=iter(sheet.values)
            header=next(rows)
            require(len(header)==6 and all(str(x).lower().strip().startswith(y) for x,y in
                     zip(header,('image',)+LABELS)))
            d={}
            for key,*fields in rows:
                require(isinstance(key,str) and key not in d and len(fields)==5 and
                        all(bit in (0,1,'0','1') for bit in fields))
                d[key]=tuple(int(bit) for bit in fields)
            require(len(d)==700)
            sheets.append(d)
        wb.close()
    require(all(d.keys()==sheets[0].keys() for d in sheets))
    # Join on actual image keys, never Excel row positions.
    out=[tuple(d[k] for d in sheets) for k in sheets[0] if 'uveitis' in k.lower()]
    require(len(out)==N)
    return out


def voted(readers):
    return tuple(int(sum(bits)>=2) for bits in zip(*readers))


def cross(rows):
    table=[]
    for i,kind in enumerate(SCREENS):
        vals=[x[i] if i<4 else voted(x[1:]) for x in rows]
        for g in (1,0):
            group=[v[:4] for v in vals if v[-1]==g]
            entry=dict(screen=kind,overall_good=g,n=len(group))
            entry.update({key+'_fail':sum(v[j]==0 for v in group)
                          for j,key in enumerate(LABELS[:4])})
            entry.update({f'fail_{n}':sum(v.count(0)==n for v in group) for n in range(5)})
            table.append(entry)
    return table


def votes(rows):
    table=[]
    for j,name in enumerate(LABELS):
        for g in (1,0):
            r=[sum(v[j]==0 for v in x[1:]) for x in rows if x[0][j]==g]
            table.append(dict(label=name,expert_good=g,
                              **{f'poor_votes_{k}':r.count(k) for k in range(4)}))
    return table


def linked(rows):
    table=[]
    for k in (2,3):
        keep=[x for x in rows if sum(v[4] for v in x[1:])>=k]
        # Require at least k readers each rating both good overall and a named issue.
        def count(r,j):
            return sum(sum(v[4] and (0 in v[:4] if j==4 else v[j]==0)
                           for v in x[1:])>=k for x in r)
        row=dict(min_readers=k,overall_good=len(keep))
        for j,name in enumerate(LABELS[:4]+('any',)):
            row[name]=count(keep,j)
            row[name+'_expert_also']=count([x for x in keep if x[0][4] and
                (0 in x[0][:4] if j==4 else x[0][j]==0)],j)
        table.append(row)
    return table


def calculate(rows):
    return {'quality.csv':cross(rows),'votes.csv':votes(rows),'joint.csv':linked(rows)}


def stored():
    out={}
    for file in ('quality.csv','votes.csv','joint.csv'):
        with (BASE/file).open(encoding='utf-8',newline='') as stream:
            out[file]=[{k:(v if k in ('label','screen') else int(v)) for k,v in r.items()}
                       for r in csv.DictReader(stream)]
    return out


def check(tables):
    t={(r['screen'],r['overall_good']):r for r in tables['quality.csv']}
    u={(r['label'],r['expert_good']):r for r in tables['votes.csv']}
    require(len(t)==10 and len(u)==10 and len(tables['joint.csv'])==2)
    for name in SCREENS:
        require(t[name,1]['n']+t[name,0]['n']==N)
        for g in (1,0):
            r=t[name,g]
            require(r['n']==sum(r[f'fail_{i}'] for i in range(5)))
            require(sum(r[k+'_fail'] for k in LABELS[:4])==sum(i*r[f'fail_{i}'] for i in range(5)))
    def bad(s,key):
        return t[s,0]['n'] if key=='overall' else sum(t[s,g][key+'_fail'] for g in (1,0))
    for key,expected in zip(LABELS,[7,29,13,47,26]):
        require(bad('expert',key)==expected)
        v=[[u[key,g][f'poor_votes_{i}'] for i in range(4)] for g in (0,1)]
        require(sum(v[0])==expected and sum(v[1])==N-expected)
        require(sum(row[2]+row[3] for row in v)==bad('vote',key))
        require(sum(i*a for row in v for i,a in enumerate(row))==
                sum(bad('reader'+str(i),key) for i in (1,2,3)))
    for r in tables['joint.csv']:
        k=r['min_readers']
        require(sum(u['overall',g][f'poor_votes_{i}'] for g in (1,0) for i in range(4-k))==
                r['overall_good'])
        for field in LABELS[:4]+('any',):
            require(0<=r[field+'_expert_also']<=r[field]<=r['any']<=r['overall_good'])
    print('Overall good, among these low contrast and any issue')
    for s in SCREENS:
        r=t[s,1]
        print(s,r['n'],r['contrast_fail'],r['n']-r['fail_0'])
    print('Minimum independent readers, overall good, paired low contrast, paired any issue')
    for r in tables['joint.csv']:
        print(r['min_readers'],r['overall_good'],r['contrast'],r['any'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group()
    group.add_argument('--books',type=Path,help='Optional directory with two exact quality-only XLSX files')
    group.add_argument('--zip',type=Path,help='Optional existing local Dataset.zip, read only the two named books')
    args=p.parse_args()
    observed=stored()
    if args.books or args.zip:
        if args.books:
            data={name:(args.books/name).read_bytes() for name in BOOKS}
        else:
            with zipfile.ZipFile(args.zip) as archive:
                require(all(archive.getinfo(name).file_size==size
                            for name,size in zip(BOOKS,(29156,70042))))
                data={name:archive.read(name) for name in BOOKS}
        require(calculate(labels(data))==observed)
        print('Source-verified on 100 uveitis photographs')
    check(observed)


if __name__=='__main__':
    main()
