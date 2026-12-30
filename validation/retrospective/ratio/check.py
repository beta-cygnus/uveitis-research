"""Conditional bounds from independently read chart positions, Marie et al."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

# Original embedded image coordinates, upper-left origin. No correspondence
# between ordered marks, no inference of an identifier from horizontal jitter.
START = [(1205,1010), (1198,1102), (1205,1102), (1213,1102), (1202,1126), (1209,1126)]
END = [(x,1149) for x in (1365,1373,1380,1387,1394,1401)]
EARLY = [(622,1290), (622,1348), (612,1366), (622,1368), (622,1376), (632,1377),
         (612,1381), (632,1382), (622,1385), (622,1402), (622,1410), (622,1418)]
LATE = [(1175,1355), (1175,1388), (1175,1401), (1185,1408), (1165,1409), (1175,1412),
        (1175,1418), (1175,1427), (1175,1440), (1170,1448), (1180,1451), (1175,1533)]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def minimum_loss(error):
    # Amplitude falls as y increases. Move earlier dots down and later dots up
    # to allow the most ties and increases. Match the lowest eligible y first.
    a = sorted(y+error for _,y in EARLY)
    b = sorted(y-error for _,y in LATE)
    kept = 0
    for upper in a:
        if b[kept] <= upper:
            kept += 1
    # The largest disjoint-tail count must agree with this constructive bound.
    bound = max(sum(y <= k for y in a)+sum(y > k for y in b)-12 for k in a)
    need(bound == 12-kept, "Threshold and matching differ")
    return bound


def inspect(path):
    from io import BytesIO
    from PIL import Image
    from pypdf import PdfReader
    need(sha256(path.read_bytes()).hexdigest() ==
         "7ac9d0c558c0c6e465926998c6d357fa4e58a6ce129a928e13a7388b8d61adb8", "PDF version")
    doc = PdfReader(path)
    a, b = [Image.open(BytesIO(doc.pages[p].images[0].data)) for p in (9,10)]
    need((a.size, b.size, b.mode) == ((1920,2500),(1350,1747),"CMYK"), "Original figures")
    gray = a.convert("L")
    for x,y in START+END:
        off_axis = sum(gray.getpixel((i,j)) < 70 for i in range(x-2,x+3)
                       for j in range(y-2,y+3) if j not in (1148,1149))
        need(off_axis >= (2 if y == 1149 else 8), ("Inflammation",x,y))
    for x,y in EARLY+LATE:
        # Exclude principal bar edges, error bars and caps.
        dark = sum(b.getpixel((i,j))[3] > 165 for i in range(x-2,x+3)
                   for j in range(y-2,y+3) if i not in (621,622,1174,1175)
                   and j not in (1365,1366,1376,1377,1385,1412,1425,1426,1437))
        need(dark >= 3, ("Amplitude",x,y))
    print("PASS PDF version and dark ink near the candidate positions")


def main():
    cli = ArgumentParser()
    cli.add_argument("--pdf", type=Path)
    args = cli.parse_args()
    need(len(START) == len(END) == 6 and len(EARLY) == len(LATE) == 12, "Reading")
    need(sum(y+7 < 1393 for _,y in EARLY) == 9 and sum(y-7 > 1393 for _,y in LATE) == 10,
         "Separated counts")
    for error, target in ((0,8), (1,8), (2,7), (7,7), (8,6)):
        low = minimum_loss(error)
        need(low == target, "Reading sensitivity")
        print("Vertical allowance", error, "minimum ratio drops", low,
              "joint lower bounds for 4, 5, 6 animals", [max(0,g+low-12) for g in (4,5,6)])
    if args.pdf:
        inspect(args.pdf)


if __name__ == "__main__":
    main()
