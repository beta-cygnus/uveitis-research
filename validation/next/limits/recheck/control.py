"""Reconstruct summary scenarios from Vats et al., Supplementary Data 21.

No cross-date keys. All slot labels are spreadsheet columns, never animal IDs.
"""
from argparse import ArgumentParser
import csv
from decimal import Decimal
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import combinations
from pathlib import Path
from statistics import mean
from xml.etree import ElementTree as et
from zipfile import ZipFile

DIR = Path(__file__).resolve().parent
BOOK = "bafadebf41172439b419543eb22c745f3c1025aab4b56ffec58283318519984c"
DA = ("0.0001","0.001","0.01","0.1","1","10","30")
LABELS = ("control","other")
XS = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ")+("AA","AB","AC","AD","AE","AF","AG")
HEADER = ("block","week","sheet_column")+tuple(f"{wave}_{s}" for wave in "ab" for s in DA)


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def verify(path,rows,write=False):
    s = StringIO()
    csv.writer(s,lineterminator="\n").writerows(rows)
    if write:
        path.write_text(s.getvalue(),encoding="utf8",newline="\n")
    need(path.read_text(encoding="utf8")==s.getvalue(),"Changed "+path.name)


def parse(path):
    need(sha256(path.read_bytes()).hexdigest()==BOOK,"Wrong workbook version")
    with ZipFile(path) as book:
        tree = lambda name: et.fromstring(book.read("xl/"+name))
        names = [s.get("name") for s in tree("workbook.xml").findall(".//{*}sheet")]
        need(len(names)==17 and names[1]=="Figure 1E-G&Figure S1","Unexpected sheet")
        strings = ["".join(e.itertext()) for e in tree("sharedStrings.xml").findall("{*}si")]
        cells = {}
        for cell in tree("worksheets/sheet2.xml").findall(".//{*}c"):
            v = cell.findtext("{*}v")
            if v is not None:
                cells[cell.get("r")] = strings[int(v)] if cell.get("t")=="s" else v
    for i in (2,12,22):
        need(cells["B"+str(i)]=="water (baseline)" and "8 weeks" in cells["R"+str(i)],"Control labels")
    for i in (63,73,83):
        need(cells["B"+str(i)].startswith("water") and cells["R"+str(i)].startswith("8-AG"),"Endpoint labels")
    def value(k,i):
        d = Decimal(cells[k+str(i)])
        q = d.quantize(Decimal("0.001"))
        need(abs(d-q)<Decimal("1e-10"),"Excess rounding")
        return q
    for row,second,repeat,steps in ((3,32,64,DA),(13,43,74,DA),(23,54,84,("0.01","0.1","1","10","100"))):
        for j,s in enumerate(steps):
            for start in (row,second,repeat):
                need(Q(cells["A"+str(start+j)])==Q(s),"Strength")
            need(all(k+str(row+j) not in cells for k in ("AF","AG")),"Extra control values")
            need(all(value(k,row+j)>0 for k in XS[17:31]),"Check retained response")
            need(all(value(k,repeat+j)==0 for k in ("B","C")),"Check zero columns")
            need([value(k,row+j) for k in XS[17:31]]==[value(k,repeat+j) for k in XS[3:17]],"Control repeat")
            need([value(k,second+j) for k in XS[17:33]]==[value(k,repeat+j) for k in XS[17:33]],"Other repeat")
    out = [HEADER]
    for name,starts in zip(LABELS,((3,13),(32,43))):
        for week,cols in [(0,XS[1:17]),(8,XS[17:(31 if name=="control" else 33)])]:
            for c in cols:
                out.append((name,week,c,*(str(value(c,b+i)) for b in starts for i in range(7))))
    return out


def records():
    with (DIR/"columns.csv").open(encoding="utf8",newline="") as f:
        r = csv.DictReader(f)
        need(tuple(r.fieldnames)==HEADER,"Schema")
        out = {}
        for row in r:
            k = row["block"],int(row["week"])
            a,b = [[Q(row[w+"_"+s]) for s in DA] for w in "ab"]
            out.setdefault(k,[]).append((row["sheet_column"],dict(a=a,b=b,P=[y-x for x,y in zip(a,b)])))
    need(len(out)==4,"Block count")
    for k,v in out.items():
        ids = XS[1:17] if k[1]==0 else XS[17:(31 if k[0]=="control" else 33)]
        need(tuple(x[0] for x in v)==ids,"Wrong column list")
    return out


def decimal(x):
    return f"{float(x):.8f}"


def changes(data):
    rows = [("quantity","DA","control_start16","control_end14","control_end16","naive_delta14","delta16",
             "retained_delta_low","retained_delta_high","other_delta","contrast16","retained_contrast_low","retained_contrast_high")]
    for w in ("b","P","a"):
        for j,s in enumerate(DA):
            def col(group,week):
                return [v[w][j] for _,v in data[group,week]]
            x,y = col("control",0), col("control",8)
            v = mean(col("other",8))-mean(col("other",0))
            loss = [mean(y)-mean(sub) for sub in combinations(x,14)]
            low,high = min(loss),max(loss)
            need(len(loss)==120 and low==mean(y)-mean(sorted(x)[2:]) and
                 high==mean(y)-mean(sorted(x)[:-2]),"Deletion bound")
            z = sum(y)/16
            fields = (mean(x),mean(y),z,mean(y)-mean(x),z-mean(x),low,high,v,v-z+mean(x),v-high,v-low)
            rows.append((w,s,*map(decimal,fields)))
            if w in ("b","P") and s in ("30","1"):
                print(w,s,"retain",round(float(low),3),round(float(high),3),"with zeros",round(float(z-mean(x)),3))
    return rows


if __name__=="__main__":
    p = ArgumentParser()
    p.add_argument("--book",type=Path)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    if args.book:
        verify(DIR/"columns.csv",parse(args.book),args.write)
        print("PASS 19 control duplicates, zero columns and 19 other duplicates")
    verify(DIR/"changes.csv",changes(records()),args.write)
    print("PASS all 120 candidate omissions for 21 level/quantity combinations")
