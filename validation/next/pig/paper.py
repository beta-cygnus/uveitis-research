"""Offline exploratory provenance checks against Kiraly et al. Table 2 and Fig. 5."""
import argparse
import csv
from datetime import date
from fractions import Fraction as Q
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import io
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
DISPLAYS = {"vehicle":"first","Low dose":"middle","High dose":"last"}
XHASH = "3799286c5c14a36f712dab384316ebc739102264a2cc9fea02eb28d49a9937f4"
PHASH = "47bcc553ce58e3ebee221e8fcfef72eef346c3fcd520ec40751ab97749badca4"


def check(v, why):
    if not v:
        raise ValueError(why)


def read(path):
    with path.open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def inputs(base):
    reports = read(base/"reports.csv")
    roster = {name:set() for name in DISPLAYS.values()}
    for rec in reports:
        group,animal,_ = rec["path"].split("/")
        check(animal==rec["animal"],"Animal key changed")
        roster[DISPLAYS[group]].add(animal)
    check(len(reports)==72 and all(len(v)==4 for v in roster.values()),"Report count")
    keys = set.union(*roster.values())
    data = {(r["animal"],r["eye"],r["visit"],r["adapt"],int(r["step"])):r
            for r in read(base/"printed.csv")}
    check(len(keys)==12 and len(data)==288,"Expected 12 animals")
    gaps = []
    for animal in keys:
        for side,visit in (("OD","base"),("OD","later"),("OS","later")):
            for wave,n in (("DA",6),("LA",2)):
                for j in range(1,n+1):
                    r = data[animal,side,visit,wave,j]
                    label = "Single" if wave=="DA" else "Single 1Hz" if j==1 else (
                        "Cont.30Hz" if side=="OD" else "Cont.28Hz")
                    check(r["label"]==label,"Wave label mismatch")
        first,last = [date.fromisoformat(data[animal,"OD",v,"DA",1]["day"])
                      for v in ("base","later")]
        gaps.append((last-first).days)
    check(sorted(gaps)==[53]*2+[54]*10,"Unexpected day interval")
    hist = read(HERE/"histology.csv")
    check(len(hist)==len({r["animal"] for r in hist})==9,"Histology roster")
    check(all((r["animal"],r["eye"],"later","DA",1) in data and r["detachment"]=="4"
              for r in hist),"Unlinked tissue record")
    shared = {r["animal"] for r in hist if (r["animal"],r["eye"],"base","DA",1) in data}
    check(shared=={"B416","B417","B426"},"Two-visit keys changed")
    return data,{k:sorted(v) for k,v in roster.items()},reports


def marks(row):
    a,b,H,L = [Q(row[x]) for x in ("y_high","y_low","high","low")]
    slope = (H-L)/(b-a)
    return [H-(Q(z)-a)*slope for i in range(1,5) if (z:=row["y"+str(i)])],slope


def change(data,panel,animal,step,side,modify=0):
    field = dict(A="b_ms",B="b_uv",C="a_ms",D="b_uv")[panel]
    def value(eye,visit):
        r = data[animal,eye,visit,("DA" if panel in "AB" else "LA"),step]
        return Q(r[field])+modify*Q(r["a_uv"])
    x,y = value("OD","base"),value(side,"later")
    pad = Q(1,20) if panel in "AC" else Q(1+abs(modify),200)
    check(min(x,y)>pad,"Nonpositive amplitude or time")
    return (100*(y/x-1),100*((y-pad)/(x+pad)-1),100*((y+pad)/(x-pad)-1))


def compare(dots,intervals):
    """Best worst gap across all bijections in percentage points."""
    check(len(dots)==len(intervals),"Different denominators")
    raw = max(abs(x-y) for x,y in zip(sorted(dots),sorted(r[0] for r in intervals)))
    adjusted = min(max(max(0,l-z,z-h) for z,(_,l,h) in zip(dots,perm))
                   for perm in permutations(intervals))
    return raw,adjusted


def cases(data,roster,chart):
    for row in chart:
        panel,display = row["panel"],row["display"]
        dots,slope = marks(row)
        animals = roster[display]
        omissions = animals if len(dots)==3 else ("",)
        for missing in omissions:
            for step in (range(1,7) if panel in "AB" else [1 if panel=="C" else 2]):
                for modify in ((0,-1,1) if panel=="D" else (0,)):
                    vals = [change(data,panel,a,step,"OD",modify) for a in animals if a!=missing]
                    raw,corrected = compare(dots,vals)
                    yield dict(panel=panel,display=display,omitted_candidate=missing,step=step,
                               formula={0:"printed",-1:"b-a",1:"b+a"}[modify],
                               max_gap_pp=f"{float(raw):.3f}",
                               gap_after_rounding_pp=f"{float(corrected):.3f}",
                               **{f"compatible_{r}px":int(corrected<=2*r*slope) for r in (2,4,8)})


def wrong_side_diagnostic(data,roster,chart):
    # Deliberate negative control. These crossed-eye changes are NOT outcomes.
    for row in chart:
        if row["panel"]!="D":
            continue
        names = roster[row["display"]]
        dots,slope = marks(row)
        choices = []
        for sides in product(("OD","OS"),repeat=4):
            vals = [change(data,"D",a,2,s) for a,s in zip(names,sides)]
            raw,d = compare(dots,vals)
            # A constructive upper limit. Translate both ticks together and
            # move individual markers, with central archive values fixed.
            shift = [(x-y)/slope for x,y in zip(sorted(t[0] for t in vals),sorted(dots))]
            sufficient = max(max(map(abs,shift)),max(shift)-min(shift))/2
            choices.append((raw,d,sides,sufficient))
        best = min(choices)
        passed = [sum(d<=2*r*slope for _,d,_,_ in choices) for r in (2,4,8)]
        certain = [sum(s<=r for *_,s in choices) for r in (2,4,8)]
        print("D diagnostic only",row["display"],"allowed at 2/4/8 px",passed,
              "best worst discrepancy",round(float(best[0]),3),"pp")
        if row["display"]=="first":
            check(passed==certain==[1,1,2], "Shared chart axis or rounding sensitivity")
            check([a for a,s in zip(names,best[2]) if s=="OD"]==["B422"],"Diagnostic changed")


def verify_xml(path,roster):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest()==XHASH,"Article version mismatch")
    tree = ET.fromstring(raw)
    rows = tree.findall(".//table-wrap[@id='tbl2']//tr")
    extracted = []
    for tr in rows[1:]:
        label,animal,*v = ["".join(c.itertext()).strip() for c in tr]
        group,side = label.rsplit(", ",1)
        display = next(v for k,v in DISPLAYS.items() if k.casefold()==group.casefold())
        check(animal in roster[display],"Group key mismatch")
        extracted.append([animal,{"R":"OD","L":"OS"}[side],*v])
    check(sorted(extracted)==[list(r.values()) for r in read(HERE/"histology.csv")],
          "Histology mismatch")
    print("PASS Table 2, nine keyed rows")


def verify_chart(path,chart):
    from pypdf import PdfReader
    check(sha256(path.read_bytes()).hexdigest()==PHASH,"Article PDF mismatch")
    img = PdfReader(path).pages[5].images[0].image.convert("RGB")
    check(img.size==(1500,1930),"Figure dimensions")
    pix = img.convert("L").load()
    for row in chart:
        x = int(row["x_tick"])
        for key in ("y_high","y_low"):
            y = float(row[key])
            weights = [(j,sum(255-pix[i,j] for i in range(x,x+14)))
                       for j in range(round(y)-9,round(y)+10)]
            pos = sum(v*w for v,w in weights)/sum(w for _,w in weights)
            check(abs(pos-y)<0.1,"Tick")
        c = dict(first=2,middle=0,last=1)[row["display"]]
        for i in range(1,5):
            if not row[f"x{i}"]:
                continue
            u,v = int(row[f"x{i}"]),int(row[f"y{i}"])
            pixels = [img.getpixel((u+a,v+b)) for a,b in product(range(-7,8),repeat=2)
                      if a*a+b*b<=49]
            check(sum(p[c]-max(p[j] for j in range(3) if j!=c)>25 for p in pixels)>=130,
                  "Insufficient marker colour support")
    print("PASS Figure 5 tick and marker support")


def verify_reports(folder,reports,data):
    from pypdf import PdfReader
    for rec in reports:
        file = folder/rec["path"]
        check(sha256(file.read_bytes()).hexdigest()==rec["sha256"],"Changed report")
        page = PdfReader(file).pages[0]
        raw = page.get_contents().get_data()
        segments = re.findall(rb"([0-9.]+) ([0-9.]+) m\n([0-9.]+) ([0-9.]+) l\nS\n",raw)
        xx = [x for x,y,u,v in (map(float,t) for t in segments)
              if 0<u-x<4 and 80<x<760 and 125<y<310]
        check(len(xx)>800 and (max(xx)<423 if rec["eye"]=="OD" else min(xx)>423),
              "Trace slot")
        text = page.extract_text()
        lines = [line.split() for line in text.splitlines() if re.match(r"^\d+: ",line)]
        check(len(lines)==(6 if rec["adapt"]=="DA" else 2),"Data rows")
        for cells in lines:
            r = data[rec["animal"],rec["eye"],rec["visit"],rec["adapt"],int(cells[0][:-1])]
            check(cells[1]==r["eye"]+"-1" and cells[-5:]==[
                r[k] for k in ("a_ms","b_ms","a_uv","b_uv","averages")],"Numeric fields")
    print("PASS 72 report slots and 288 printed data rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base",type=Path,default=HERE,help="Folder containing printed.csv and reports.csv")
    parser.add_argument("--xml",type=Path)
    parser.add_argument("--pdf",type=Path)
    parser.add_argument("--reports",type=Path,help="Path to the extracted ERG directory")
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data,roster,reports = inputs(args.base)
    chart = read(HERE/"chart5.csv")
    rows = list(cases(data,roster,chart))
    check(len(rows)==84 and not any(r["compatible_8px"] for r in rows if r["panel"] in "AB"),
          "Dark-series discrepancy changed")
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    result = HERE/"archive-diagnostic.csv"
    if args.write:
        result.write_text(out.getvalue(),encoding="ascii",newline="\n")
    check(out.getvalue()==result.read_text(encoding="ascii"),"Diagnostic results changed")
    wrong_side_diagnostic(data,roster,chart)
    if args.xml:
        verify_xml(args.xml,roster)
    if args.pdf:
        verify_chart(args.pdf,chart)
    if args.reports:
        verify_reports(args.reports,reports,data)
    print("PASS tissue linkage and Figure 5 discrepancies")


if __name__=="__main__":
    main()
