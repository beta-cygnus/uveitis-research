"""Wang et al., Fig. 3 A/B. No side, animal or date join is assumed."""
from argparse import ArgumentParser
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from xml.etree import ElementTree as et
from zipfile import ZipFile

# Worksheet order, columns A and B respectively.
CLIN = ((3,2,3,2,2,3),(1,1,0,2,1,0))
PATH = ((4,3,3,3,2,3),(1,1,0,2,1,1))


def need(ok):
    if not ok:
        raise ValueError("Rating check failed")


def source(file):
    need(sha256(file.read_bytes()).hexdigest()=="015671973fbf2ba20b265b3aa21c41894daeb69793a6f29e60559988801ac248")
    with ZipFile(file) as z:
        names=[e.get("name") for e in et.fromstring(z.read("xl/workbook.xml")).findall(".//{*}sheet")]
        need(len(names)==46)
        for name,expected in (("FIG. 3A",CLIN),("FIG. 3B",PATH)):
            i=names.index(name)+1
            nodes=et.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            cells={c.get("r"):c.findtext("{*}v") for c in nodes.findall(".//{*}c") if c.find("{*}v") is not None}
            need(set(cells)=={"A1"}|{c+str(j) for c in "AB" for j in range(2,9)})
            need(expected==tuple(tuple(int(cells[c+str(j)]) for j in range(3,9)) for c in "AB"))


def ranks(xs):
    # Twice each midrank minus n+1.
    return tuple(sum((v>x)-(v<x) for x in xs) for v in xs)


def main():
    parser=ArgumentParser()
    parser.add_argument("--book",type=Path)
    args=parser.parse_args()
    if args.book:
        source(args.book)
    for col,x,y in zip("AB",CLIN,PATH):
        a,b=ranks(x),ranks(y)
        num=lambda t:sum(i*j for i,j in zip(a,t))
        den=sum(i*i for i in a)*sum(j*j for j in b)
        vals=[num(r) for r in set(permutations(b))]
        need(len(vals)==30 and num(b)==max(vals)==-min(vals)>0)
        print(col,"squared extreme",F(num(b)**2,den),"range",min(vals)/den**.5,max(vals)/den**.5)
    print("PASS 30 distinct orderings per group")


if __name__=="__main__":
    main()
