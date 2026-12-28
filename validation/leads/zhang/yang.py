"""Post hoc figure audit. No tracking across groups, waves or dates.

Yang et al., Exp Mol Med 54, 261 (2022), Fig 7b. DOI 10.1038/s12276-022-00733-z.
CC BY 4.0. Rounded graphical readings from the full-resolution PDF.
"""
from argparse import ArgumentParser
from hashlib import sha256
from math import sqrt
from pathlib import Path
from statistics import mean, stdev


# Origin at top left of PDF image object 148. Columns in separate panels have
# unrelated orders. Each entry is bar y, upper whisker y, and visible centres.
PANELS = {
    "photopic b": (200,
                   (690, 672, ((231,667),(225,688),(237,693),(231,710))),
                   (757, 749, ((258,753),(270,754),(282,752),(270,770)))),
    "scotopic a": (300,
                   (697, 681, ((517,678),(511,694),(523,698),(517,718))),
                   (765, 743, ((556,733),(556,768),(562,777),(550,781)))),
}
HEIGHT = 786.5 - 634.5


def check(ok, message):
    if not ok:
        raise ValueError(message)


def inspect_pdf(path):
    """Optional check of manual landmarks in the exact NIH article PDF. Needs Pillow."""
    from io import BytesIO
    from PIL import Image
    data = path.read_bytes()
    check(sha256(data).hexdigest() == "45906c6bd573d1c3721a12990079b827c9394c224ad74b231953efc263b26841",
          "Expected PMC8979956.1.pdf")
    # Native CMYK JPEG stream in this pinned version, without PDF-page rescaling.
    raw = Image.open(BytesIO(data[7648654:7648654+171765]))
    check(raw.mode == "CMYK" and raw.size == (950, 803), "Wrong image object")
    im = raw.point(lambda x: 255-x).convert("RGB")
    for full, control, eau in PANELS.values():
        axis = 192 if full == 200 else 478
        for y in (635, 786):
            check(sum(max(im.getpixel((x,y))) < 180 for x in range(axis-7, axis)) >= 4,
                  "Axis tick not found")
        for red, (bar, cap, dots) in enumerate((control, eau)):
            cx = round(mean(x for x, _ in dots))
            for y, width in ((bar, 20), (cap, 14)):
                check(max(sum(max(im.getpixel((i,j))) < 180 for i in range(cx-17,cx+18))
                          for j in range(y-1, y+2)) >= width, "Bar or cap not found")
            for x,y in dots:
                yy = []
                for i in range(x-4,x+5):
                    for j in range(y-4,y+5):
                        r,g,b = im.getpixel((i,j))
                        target = r > 155 and max(g,b) < 100 if red else max(r,g,b) < 110
                        if target:
                            yy.append(j)
                check(len(yy) >= 40 and abs(mean(yy)-y) < 1, "Marker not confirmed")
    print("PASS PDF identity and local tick, bar, cap and marker checks")


def gap(control, eau, radius, k):
    """Lower bound in pixels on control minimum minus EAU maximum from moments."""
    c, uc, _ = control
    e, ue, _ = eau
    return e-c-k*((c-uc)+(e-ue))-4*k*radius


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, help="Optional original NIH PDF for landmark checks")
    args = parser.parse_args()
    if args.pdf:
        inspect_pdf(args.pdf)
    for name, (full, control, eau) in PANELS.items():
        for m, u, dots in (control, eau):
            vals = [y for _,y in dots]
            check(len(vals)==4 and abs(mean(vals)-m) <= 1 and abs(mean(vals)-stdev(vals)-u) <= 1,
                  "Four-marker mean or sample SD incompatible with rounded bar or cap")
        print(name, "radius_px  ordered/16  minimum_gap_uV  moment_margin_px_sample  population")
        for r in (1,2,3,5):
            distances = [y-x-2*r for _,x in control[2] for _,y in eau[2]]
            minimum = min(distances)*full/(HEIGHT+2*r)
            ordered = sum(d>0 for d in distances)
            check(ordered==16, "Cross-group ordering no longer holds")
            print(r, ordered, f"{minimum:.3f}", f"{gap(control,eau,r,1.5):.3f}",
                  f"{gap(control,eau,r,sqrt(3)):.3f}")
    print("PASS both captioned week-3 panels. No same-eye changes estimated.")


if __name__ == "__main__":
    main()
