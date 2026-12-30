"""Check Figure 2B against the NIH reading. Optional publisher JPEG replay."""
from argparse import ArgumentParser
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZES = {2:(811, 516), 3:(811, 466), 4:(811, 868)}
NAMES = ("Reg-2.3", "Vit_D-15")
# Paired counts of the displayed fundus grades 0 to 4, by arm, plus P19 in tenths.
ROWS = {8:(((0,3,4,3,0), (5,5,0,0,0)), (20,5)),
        10:(((0,1,3,3,3), (4,5,1,0,0)), (29,7)),
        12:(((0,0,4,1,5), (4,4,0,1,1)), (35,11))}
# Publisher JPEG. First arm x, grade zero and grade four y, line chart x.
BOXES = {8:(330,483,356,136), 10:(516,486,371,160), 12:(709,486,371,185)}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def disk_counts(gray, center, zero, four, threshold):
    disk = [(i,j) for i,j in product(range(-2,3), repeat=2) if i*i+j*j <= 4]
    candidates = []
    for k in range(5):
        y0 = round(zero+k*(four-zero)/4)
        for x,y in product(range(center-24,center+25),range(y0-2,y0+3)):
            total = sum(gray[x+i,y+j] for i,j in disk)
            if total < threshold*len(disk):
                candidates.append((total,x,y,k))
    found = []
    for _, x, y, k in sorted(candidates):
        if all((x-a)**2+(y-b)**2 >= 25 for a,b,_ in found):
            found.append((x,y,k))
    return tuple(sum(grade == k for _,_,grade in found) for k in range(5))


def line(red, gray, x):
    def center(values):
        return sum(i*w for i,w in values)/sum(w for _,w in values)
    def tick(y):
        return center([(j,255-gray[i,j]) for i,j in product(range(22,25),range(y-2,y+3))])
    zero, four = tick(484), tick(344)
    scores = []
    for cutoff in (120,140,160,180):
        marks = []
        for i,j in product(range(x-2,x+3),range(356,425)):
            r,g,b = red[i,j]
            if r-max(g,b) > cutoff:
                marks.append((j,r-max(g,b)))
        scores.append(4*(zero-center(marks))/(zero-four))
    return min(scores), max(scores)


def main():
    cli = ArgumentParser()
    cli.add_argument("--root", type=Path, help="Project root")
    cli.add_argument("--images", nargs=3, type=Path, help="Publisher JPEGs 2, 3, 4 in order")
    opt = cli.parse_args()
    root = opt.root or next(p for p in HERE.parents if (p/"mouse/marks.csv").is_file())
    with (root/"mouse/marks.csv").open(encoding="utf8", newline="") as f:
        marks = [r for r in DictReader(f) if r["figure"] == "2"]
    with (HERE/"figures.csv").open(encoding="utf8", newline="") as f:
        files = list(DictReader(f))
    require(len(files) == 3 and len(marks) == 60, "Receipt counts")
    for i, row in enumerate(files,2):
        require(row["url"].endswith(f"1-s2.0-S0014483526004689-gr{i}.jpg")
                and tuple(int(row[col]) for col in ("width","height")) == SIZES[i], "Image identity")
        if opt.images:
            from PIL import Image
            path = opt.images[i-2]
            require(sha256(path.read_bytes()).hexdigest() == row["sha256"], "Different publisher image")
            with Image.open(path) as im:
                require(im.size == SIZES[i] and im.format == "JPEG", "Dimensions or type")
                if i == 2:
                    rgb, gray = im.convert("RGB"), im.convert("L")
    mismatch = []
    for week,(display,reported) in ROWS.items():
        x0, zero, four, red_x = BOXES[week]
        n0, step = (951,62) if week == 8 else (958,F(113,2))
        for j, arm in enumerate(NAMES):
            grades = [round((n0-int(r["y"]))/step) for r in marks
                      if r["series"] == arm and int(r["week"]) == week]
            require(tuple(grades.count(k) for k in range(5)) == display[j], "NIH counts")
            if opt.images:
                for threshold in range(20,66,5):
                    require(disk_counts(gray.load(),x0+60*j,zero,four,threshold)==display[j],
                            "Publisher counts")
            total = sum(k*v for k,v in enumerate(display[j]))
            print(week, arm, total/10, reported[j]/10)
            if total != reported[j]:
                mismatch.append((week, arm, total-reported[j]))
        if opt.images:
            lo,hi = line(rgb.load(),gray.load(),red_x)
            require(round(lo,1) == round(hi,1) == sum(k*v for k,v in enumerate(display[0]))/10,
                    "Line check")
            print("Reg line range", f"{lo:.4f}", f"{hi:.4f}")
    require(mismatch == [(10,NAMES[0],-1), (12,NAMES[0],-4)], "Discrepancy")
    print("PASS saved grade counts and author manuscript comparison")
    if opt.images:
        print("PASS three JPEG hashes, publisher Figure 2B dots and red curve")


if __name__ == "__main__":
    main()
