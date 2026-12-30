"""What markers alone can imply for a named left eye. No counts from ink size."""
import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

# The two columns compared are months 1 and 5 of Ail et al., Figure 3C.
# Coordinates are zero-based in the original 744 by 719 NCBI JPEG.
TOP = {0:496, 0.5:482, 1:469, 2:442, 3:414, 4:387}
BOTTOM = {0:684, 1:657, 2:629, 3:602, 4:575}
PLOTS = {
    "Vitreous cells": ((271, 382), TOP, ((1, 3), (0.5,))),
    "Anterior chamber cells": ((66, 177), TOP, ((0.5, 1, 2, 3), (0, 0.5))),
    "Posterior uveitis": ((271, 382), BOTTOM, ((1,), (1,))),
    "Opacity": ((66, 177), BOTTOM, ((1, 3), (1, 2))),
}
JPEG = "1cff91e3ec6bb32ecfbd95741b98b65efd9c430d8c6d99b2c0f9d17cb70e5fba"
XML = "062dbd4fce9c1feb13ee48153760847ab6fc65e6ca809c80c4f99a0b851f4905"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def check_sources(article, figure):
    if article:
        check(sha256(article.read_bytes()).hexdigest() == XML, "Article digest")
        doc = ET.parse(article)
        body = " ".join("".join(doc.find("body").itertext()).split())
        for phrase in ("left eye of NHP39", "persisted until 5 months",
                       "A summary of 4 eyes", "NHP24 and NHP39",
                       "vitreous cells present with a clear view of posterior fundus"):
            check(phrase in body, "Check figure interpretation against the Results and Methods")
        print("Article and cited wording verified.")
    if not figure:
        return
    from PIL import Image
    check(sha256(figure.read_bytes()).hexdigest() == JPEG, "Figure digest")
    with Image.open(figure) as im:
        check(im.size == (744, 719) and im.mode == "RGB", "Figure format")
        for name, (cols, levels, expected) in PLOTS.items():
            for threshold, dx, dy in product((20,40,70), (-1,0,1), (-1,0,1)):
                def marker(x, y):
                    n = 0
                    for i in range(x+dx-4, x+dx+5):
                        for j in range(y+dy-2, y+dy+3):
                            r, g, b = im.getpixel((i,j))
                            n += min(r-g, r-b) > threshold
                    return n >= 2
                found = tuple(tuple(g for g,y in levels.items() if marker(x,y)) for x in cols)
                check(found == expected, "Recheck " + name)
    print("All four pairs of visible red grade sets reproduced.")


def assignments(levels, missing):
    # Each position is one of four possible eye slots. The first is the named
    # left eye. Repeated grades may coincide. Each visible grade must occur.
    domain = levels + ((None,) if missing else ())
    return [row for row in product(domain, repeat=4)
            if set(row).difference({None}) == set(levels)]


def compare(levels, missing):
    pairs = list(product(*(assignments(v, missing) for v in levels)))
    first = {(a[0],b[0]) for a,b in pairs if a[0] is not None and b[0] is not None}
    coverage = {sum(x is not None and y is not None for x,y in zip(a,b)) for a,b in pairs}
    falls = {sum(x is not None and y is not None and x>y for x,y in zip(a,b)) for a,b in pairs}
    absent = any(a[0] is None or b[0] is None for a,b in pairs)
    return len(pairs), first, coverage, falls, absent


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--article", type=Path, help="Original PMC8844404.1.xml")
    cli.add_argument("--figure", type=Path, help="Original gr3.jpg. Requires Pillow.")
    args = cli.parse_args()
    check_sources(args.article, args.figure)
    vitreous = PLOTS["Vitreous cells"][2]
    full = compare(vitreous, False)
    partial = compare(vitreous, True)
    eligible = {(1,0.5), (3,0.5)}
    check(full == (14, eligible, {4}, {4}, False), "Full attendance")
    check(partial == (750, eligible, set(range(5)), set(range(5)), True), "Unknown attendance")
    # Assuming all four eyes were measured in the other panels too.
    check(compare(PLOTS["Posterior uveitis"][2], False)[1] == {(1,1)}, "Posterior grades")
    check(compare(PLOTS["Opacity"][2], False)[1] == {(1,1),(1,2),(3,1),(3,2)}, "Opacity")
    ac1 = PLOTS["Anterior chamber cells"][2][0]
    check(len(assignments(ac1, True)) == 24 and
          all(None not in x for x in assignments(ac1, True)), "Month 1 anterior chamber")
    print("Vitreous cells, all four measured: 14 assignments. Every eye falls.")
    print("Missing slots allowed: 750 assignments. Zero to four paired eyes.")
    print("The named eye must fall only if both readings are represented.")
    if not args.figure:
        print("Marker sets supplied by transcription. Use --figure for an independent pixel check.")


if __name__ == "__main__":
    main()
