"""Optional local-source checks. No figures, text or individual IDs are exported."""
import argparse
import csv
import hashlib
import io
from itertools import product
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
FIG = "fe67b6e07e806997a9c54efa42165469b8fa474f94e80e73630ccfae23cee2a4"
XML = "a9bf0031229382dca5e8f918ea6149a61029f87a8bf645d61eb1df68fff5353e"
# (tick column, nominal top and bottom tick rows, high and low labels in microvolts)
AXES = {
    ("a",8): (192,644,886,100,-100), ("b",8): (755,649,882,200,-300),
    ("a",10):(192,1033,1277,150,-100), ("b",10):(755,1028,1276,300,-300),
    ("a",12):(192,1421,1668,50,-150), ("b",12):(755,1420,1668,100,-300)
}


def check(value, why):
    if not value:
        raise ValueError(why)


def verify_text(path):
    raw = path.read_bytes()
    check(hashlib.sha256(raw).hexdigest()==XML, "Different manuscript version")
    root = ET.fromstring(raw)
    checks = {
        "P9": ("No animals or eyes were excluded",),
        "P14": ("between baseline and the a-wave trough","from the a-wave trough to the peak"),
        "P18": ("five mouse-level averages","both eyes assessed"),
        "P41": ("change from baseline","24.1","individual eyes shown as dots"),
    }
    for key,words in checks.items():
        p = root.find(f".//p[@id='{key}']")
        check(p is not None and all(w in "".join(p.itertext()) for w in words), key)
    print("PASS manuscript version, waveform definitions, unit and display")


def tick(pix, x, y):
    weights = [(j,sum(255-pix[i,j] for i in range(x,x+6))) for j in range(y-2,y+3)]
    return round(sum(j*v for j,v in weights)/sum(v for _,v in weights),1)


def marks(pix, x, top, bottom):
    mask = [(u,v) for u,v in product(range(-5,6),repeat=2) if u*u+v*v<=20]
    candidates = []
    for i,j in product(range(x-39,x+40),range(top+8,bottom-5)):
        if pix[i,j]<45:
            score = sum(pix[i+u,j+v] for u,v in mask)/len(mask)
            if score<18:
                candidates.append((score,i,j))
    dots = []
    for _,i,j in sorted(candidates):
        if all((i-a)**2+(j-b)**2>=64 for a,b in dots):
            dots.append((i,j))
    check(len(dots)==10,"Expected ten distinguishable dark marks")
    return sorted(j for _,j in dots)


def extract(path):
    from PIL import Image
    raw = path.read_bytes()
    check(hashlib.sha256(raw).hexdigest()==FIG, "Different figure version")
    pic = Image.open(io.BytesIO(raw)).convert("L")
    check(pic.size==(1600,1708),"Unexpected resizing")
    pix = pic.load()
    out = io.StringIO(newline="")
    writer = csv.writer(out,lineterminator="\n")
    writer.writerow(["wave","bar","week","top_y","bottom_y",*(f"y{i+1}" for i in range(10))])
    for (wave,week),(xx,top,bot,_,_) in AXES.items():
        for bar,x in zip("AB",(281,403) if wave=="a" else (844,966)):
            writer.writerow([wave,bar,week,tick(pix,xx,top),tick(pix,xx,bot),
                             *marks(pix,x,top,bot)])
    return out.getvalue()


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--xml",type=Path)
    p.add_argument("--figure",type=Path)
    p.add_argument("--write",action="store_true")
    arg = p.parse_args()
    if arg.xml:
        verify_text(arg.xml)
    if arg.figure:
        data = extract(arg.figure)
        table = HERE/"marks.csv"
        if arg.write:
            table.write_text(data,encoding="ascii",newline="\n")
        check(data==table.read_text(encoding="ascii"),"Marker coordinates changed")
        print("PASS 120 marker rows and 12 axis anchors")
    if not (arg.xml or arg.figure):
        p.error("Supply --xml or --figure")
