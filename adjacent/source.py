"""Optional verification of externally supplied publication files. No network or writes."""
import argparse
from csv import DictReader
from hashlib import sha256
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from PIL import Image
from pypdf import PdfReader

from adjacent import HERE, read


def check(test,message):
    if not test:
        raise ValueError(message)


def sources(root):
    paths = {}
    with (HERE/"sources.csv").open(encoding="utf8",newline="") as stream:
        for r in DictReader(stream):
            acc,name = r["source"].split("/")[-2:]
            loc = root/acc/name
            if not loc.is_file():
                loc = root/name
            raw = loc.read_bytes()
            check(len(raw)==int(r["bytes"]) and sha256(raw).hexdigest()==r["sha256"],"Bad source "+name)
            paths[name] = loc
    return paths


def picture(doc,page):
    images = doc.pages[page-1].images
    check(len(images)==1,"Unexpected supplement format.")
    return images[0].image.convert("RGB")


def articles(files):
    a,b = [" ".join("".join(ET.parse(files[p+".xml"]).getroot().itertext()).split())
           for p in ("PMC13148909.1","PMC11939046.1")]
    check(all("creativecommons.org/licenses/by/4.0" in x for x in (a,b)),"Licence")
    check("vitreous or anterior chamber cells were seen" in a and
          "No clinical signs of media opacity" in a,"Clinical signs")
    check("In the left eye inferior arcade of NHP2" in a and "subretinal infiltrates" in a,"Focal annotations")
    for r in read("eyes"):
        if r["animal"]=="NHP2":
            for signal in ("f","b"):
                check("from "+r[signal+"0"]+" to "+r[signal+"10"] in a,"Printed amplitude summaries")
    check("P0102" in b and "still presenting borderline reduced ERG" in b,"Named functional exception")
    check("percentage relative to left" in b,"Fellow-eye denominator")
    check("for subgroup 1 animals once during weeks 5 and 13" in b and
          "for subgroup 1 only, on weeks 9 and 13" in b,"Late cohort")
    check("ERGs were obtained at baseline, 6 and 10 weeks" in a,"Additional reported time")


def sourd(files):
    pdf = PdfReader(files["mmc1.pdf"])
    chart = picture(pdf,5)
    check(chart.size==(2426,3584),"Figure S2 raster size")
    check([picture(pdf,p).size for p in (7,9)]==[(2359,2902),(2350,2893)],"ERG figure pages")
    for x in (239,1418):
        for y in (2942,3097,3252,3407):
            check(max(chart.getpixel((x,y)))<80,"Thickness tick")
    for r in read("eyes"):
        shift = 1182 if r["animal"]=="NHP2" else 0
        right = r["eye"]=="R"
        for i in range(7):
            x0 = round(shift+(279 if right else 318)+101.3*i)
            ys = []
            for x in range(x0-14,x0+15):
                for y in range(2955,3110):
                    red,green,blue = chart.getpixel((x,y))
                    green_dot = red<70 and 82<green<140 and blue<57
                    red_dot = 145<red<190 and green<45 and blue<38
                    if green_dot if right else red_dot:
                        ys.append(y)
            check(230<len(ys)<330 and max(ys)-min(ys)<=21,"Macular marker shape")
            value = (3407-sum(ys)/len(ys))*300/(3407-2942.5)
            check(round(value)==int(r["w"+str(2*i)]),"Macular marker")
    fig = Image.open(files["gr2.jpg"]).convert("RGB")
    # Test the authored overlays only. No segmentation or lesion detection.
    for x0,y0,x1,y1,shade in ((457,273,590,354,"red"),(321,578,454,654,"red"),
                             (457,502,590,567,"red"),(594,502,725,567,"yellow")):
        hits = 0
        for x in range(x0,x1):
            for y in range(y0,y1):
                r,g,b = fig.getpixel((x,y))
                hits += (r>150 and b<100 and (g<100 if shade=="red" else g>130))
        check(hits>=100,"Missing author annotation")
    # Observed side colours above the twofold tick in the week 8 columns, Figure 6 A/B.
    fig = Image.open(files["gr6.jpg"]).convert("RGB")
    for x in (447,465):
        for y,direction in ((278,1),(674,-1)):
            r,g,b = fig.getpixel((x,y))
            check((b-r)*direction>15,"Vitreous panel colour")


def ferla(files):
    pdf = PdfReader(files["sciadv.adt9354_sm.pdf"])
    table = " ".join(pdf.pages[18].extract_text().split())
    rows = re.findall(r"Week (5|9|13) [0-6]/6 ([0-3])/3 ([0-3])/3",table)
    check(len(rows)==12,"Table S5")
    inc = read("incidence")
    for i,(week,x,y) in enumerate(rows):
        k = 2*(i//3)
        check([r["w"+week] for r in inc[k:k+2]]==[x,y],"OCT incidence")
    grades = picture(pdf,9)
    check(grades.size==(1606,2311),"Figure S6 raster size")
    lines=read("grades")
    for i,row in enumerate(lines):
        block2 = i>=3
        z,scale = (1228.5,65.75) if block2 else (1225.5,64.75)
        xs = (1216,1334,1453) if block2 else (770,887,1004)
        for x,day in zip(xs,(30,57,"Late")):
            y = round(z-scale*float(row["v"+str(day)]))
            # Some endpoints overlap. Test for a marker at the score, not unique identity.
            hit = sum(min(grades.getpixel((x+k,y+j)))<195 for k in range(-4,5) for j in range(-4,5))
            check(hit>=23,"Missing vitreous grade marker")
    # The main plot is an independent check of the surviving eyes' pooled means at each late time.
    bars = Image.open(files["sciadv.adt9354-f3.jpg"]).convert("RGB")
    for i,(x,day) in enumerate(((420,57),(436,"Late"),(527,57),(543,"Late"))):
        top = next(y for y in range(405,505) if all(max(bars.getpixel((x,y+j)))<240 for j in range(5)))
        start = 3*(i//2)
        avg = sum(float(r["v"+str(day)]) for r in lines[start:start+3])/3
        check(abs((505-top)/47-avg)<0.035,"Late means vs Figure 3")
    ratios = picture(pdf,10)
    check(ratios.size==(1129,1233),"Figure S7 raster size")
    for r in read("points"):
        for axis in ("y0","y150"):
            check(max(ratios.getpixel((int(r["tick_x"]),round(float(r[axis])))))<120,"Ratio tick")
        for k,expected in enumerate((0,128 if r["block"]=="1" else 96,212),1):
            x,y = map(int,r[f"dot{k}"].split(":"))
            check(abs(ratios.getpixel((x,y))[0]-expected)<5,"Ratio dot shade")
            neighbourhood = sum(abs(ratios.getpixel((x+i,y+j))[0]-expected)<5
                                for i,j in ((0,0),(0,1),(0,-1),(1,0),(-1,0)))
            check(neighbourhood>=4,"Ratio dot interior")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder",type=Path,help="Local directory of the seven sources.csv files.")
    f=sources(ap.parse_args().folder)
    articles(f)
    sourd(f)
    ferla(f)
    print("PASS. Seven hashes, text checks, chart positions and OCT incidence.")
    print("Manual reading remains necessary for side labels, repeated ERG values and overlaid paths.")
