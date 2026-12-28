"""Independent marker and line check. Read the original thesis and previously nominated graph values only."""
from argparse import ArgumentParser
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
import re


DIGEST = "b5d3c275d29aa470f6364e8e4c0ec5ac5dc16046e7a5dfec23ae7d5992845d4d"
PANELS = ("A2a","A2b","A2c","A2d","A3a","A3b","A3c")
SUBJECTS = range(1,7)
SHAPE = r"(?:[\d. ]+ (?:m|l|c|re)\n|h\n)+f\*"


def require(ok, note):
    if not ok:
        raise ValueError(note)


def panels(file):
    from pypdf import PdfReader
    require(sha256(file.read_bytes()).hexdigest() == DIGEST, "Unexpected thesis edition")
    pdf = PdfReader(file)
    out = {}
    # Actual panel positions within each parent Form, compared with A/B/C/D labels.
    for page,outer,indices in ((142,856,(860,858,859,857)), (143,862,(863,864,865))):
        root = pdf.pages[page-1]["/Resources"]["/XObject"]["/Meta"+str(outer)]
        for idx in indices:
            sub = root["/Resources"]["/XObject"]["/Meta"+str(idx)]
            out[PANELS[len(out)]] = sub.get_data().decode("latin1").replace("\r","")
    return out


def signature(mark):
    # Translate every control point to the first point. Rectangle width and
    # height are lengths, not positions. Preserve all drawing operations.
    x,y = map(float,mark.split()[:2])
    shape = []
    for line in mark[:-2].splitlines():
        *args,op = line.split()
        coords = tuple(round(float(s)-(0 if op=="re" and j>=2 else (x,y)[j%2]),3)
                       for j,s in enumerate(args))
        shape.append((op,coords))
    return tuple(shape),x,y


def markers(txt):
    plot,*labels = txt.split("(M)Tj")
    require(len(labels)==10, "Missing legend entry")
    signature_map = {}
    for label in labels[:6]:
        mouse = int(re.search(r"\((\d)\)Tj",label)[1])
        x,y,w,h = map(float,re.search(r"([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) re",label).groups())
        key,a,b = signature(re.search(SHAPE,label)[0])
        # Anchor at the midpoint of the horizontal legend line. Star height is asymmetric.
        signature_map[key] = mouse,x+w/2-a,y+h/2-b
    require(len(signature_map)==6, "Non-unique mouse symbol")
    traces = {m:[] for m in SUBJECTS}
    for mark in re.findall(SHAPE,plot):
        key,a,b = signature(mark)
        if key in signature_map:
            m,dx,dy = signature_map[key]
            traces[m].append((a+dx,b+dy))
    require(all(len(pts)==13 for pts in traces.values()), "Missing or repeated marker")
    return traces


def ribbons(txt):
    # Filled outlines, independently of the marker objects or their colors.
    found = re.findall(r"(?:[0-9. ]+ (?:m|l)\n){15,}h\nf",txt)
    paths = [[(float(x),float(y)) for x,y in re.findall(r"([0-9.]+) ([0-9.]+) [ml]",s)]
             for s in found]
    paths = [p for p in paths if max(x for x,y in p)-min(x for x,y in p)>1200]
    require(len(paths)==10, "Unexpected number of connecting ribbons")
    return paths


def error(poly, points):
    err = 0
    for (a,b),(c,d) in zip(points,points[1:]):
        for q in (0.25,0.5,0.75):
            x = (1-q)*a + q*c
            expected = (1-q)*b + q*d
            ys = [j+(x-i)*(l-j)/(k-i) for (i,j),(k,l) in zip(poly,poly[1:]+poly[:1])
                  if min(i,k)<x<max(i,k)]
            require(len(ys)==2, "Ambiguous ribbon edges")
            err = max(err,abs(sum(ys)/2-expected))
    return err


def read(forms):
    data = {}
    worst = 0
    for panel,form in forms.items():
        # Check axis geometry against tick marks, whose labels were read from the source.
        total = panel=="A3c"
        x0,dy = (391.5,20) if total else (355.5,112.5)
        ticks = [float(s)-4.5 for s in re.findall(r"([\d.]+) 302.25 m\n[\d.]+ 264 l",form)]
        vertical = [float(s)+4.5 for s in re.findall(r"[\d.]+ ([\d.]+) m\n(?:317.25|353.25) [\d.]+ l",form)]
        require(ticks==[x0+225*i for i in range(7)], "Time calibration")
        require(vertical==[302.25+dy*i for i in (range(0,46,9) if total else range(0,9,2))],
                "Score calibration")
        lines = ribbons(form)
        data[panel] = {}
        for m,points in markers(form).items():
            residuals = [error(p,points) for p in lines]
            worst = max(worst,min(residuals))
            require([j for j,r in enumerate(residuals) if r<0.02] == [10-m],"Line mismatch")
            weeks = []
            for t,(x,y) in enumerate(points):
                v = round((y-302.25)/dy)
                require(abs(x-x0-112.5*t)<=0.75 and abs(y-302.25-dy*v)<=0.75,"Off grid")
                require(0<=v<=(48 if total else 8),"Outside stated scale")
                weeks.append(v)
            data[panel][m] = tuple(weeks)
    print("42 marker histories, maximum line discrepancy",round(worst,5))
    return data


def aliases(data):
    # Leave both focal visits out of the entire matching step. No one-to-one
    # restriction across different targets is needed to establish uniqueness.
    keep = [t for t in range(1,13) if t not in (7,8)]
    goals = {m:tuple(data["A3c"][m][t] for t in keep) for m in SUBJECTS}
    hits = {m:[] for m in SUBJECTS}
    for ids in product(SUBJECTS,repeat=6):
        chosen = [data[p][m] for p,m in zip(PANELS,ids)]
        v = tuple(sum(c[t] for c in chosen) for t in keep)
        for m,z in goals.items():
            if v==z:
                hits[m].append(ids)
    for m in SUBJECTS:
        require(hits[m]==[(m,)*6], "Alternative cross-panel identity")
        for t in range(13):
            require(sum(data[p][m][t] for p in PANELS[:-1])==data["A3c"][m][t],"Total mismatch")
    print("Six unique component memberships without weeks 7 and 8. All 78 totals agree.")


def previous(data,source):
    with (source/"paths.csv").open(encoding="utf8",newline="") as f:
        old = {(r["panel"],int(r["mouse"][1:]),int(r["path"])):tuple(int(r["w"+str(j)])
               for j in range(13)) for r in csv.DictReader(f)}
    choices = {p:{} for p in ("A2d","A3a","A3b")}
    unknown = {(p,m,t):data[p][m][t] for p in choices for m in SUBJECTS for t in range(13)
               if len({v[t] for (k,j,i),v in old.items() if k==p and j==m})>1}
    require(unknown=={("A2d",3,9):4, ("A2d",3,10):4, ("A2d",3,11):4, ("A2d",3,12):5,
                      ("A2d",5,7):3, ("A3b",3,7):6, ("A3b",4,2):0, ("A3b",4,9):7,
                      ("A3b",6,2):2},"Earlier ambiguity set changed")
    with (source/"readings.csv").open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f):
            p,i = row["panel"],int(row["reading"])
            y = {m:old[p,m,int(k)] for m,k in zip(SUBJECTS,row["paths"].split("|"))}
            choices[p][i] = y
            require((y==data[p]) == (row["nominated"]=="1"),"Earlier nomination changed")
    # Use only the total and previously unexamined fundus components to select
    # among the earlier alternatives, ignoring the three newly extracted target panels.
    residual = {(m,t):data["A3c"][m][t]-sum(data[p][m][t] for p in PANELS[:3])
                for m in SUBJECTS for t in range(1,13)}
    matches = [ids for ids in product(*choices.values())
               if all(sum(choices[p][i][m][t] for p,i in zip(choices,ids))==z
                      for (m,t),z in residual.items())]
    require(tuple(map(len,choices.values()))==(8,1,16),"Missing historical readings")
    require(matches==[(4,1,10)],"New or missing reconstruction")
    print("All 234 nominated readings match. One of 128 candidates fits the residual total.")


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path)
    p.add_argument("source",type=Path,help="Directory containing paths.csv and readings.csv")
    args = p.parse_args()
    data = read(panels(args.pdf))
    aliases(data)
    previous(data,args.source)
    falls = sum(a>b for row in data["A3c"].values() for a,b in zip(row[1:],row[2:]))
    require(falls==12 and data["A3c"][5][12]==44 and data["A2d"][6][5:7]==(1,2),
            "Unexpected caption comparison")
    for m in (4,6):
        print("M",m,"weeks 7-8",[(key,data[key][m][7:9]) for key in PANELS[3:]])


if __name__=="__main__":
    main()
