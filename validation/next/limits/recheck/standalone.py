"""Check the two ERG blocks in Napier et al. Supp. Fig. 1. See Standalone.md."""
from argparse import ArgumentParser
from hashlib import sha256
from math import fsum
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

SHA = "f9d3b725dc5850bb8ac9e80ca40bbf2de4d3f9ee72eca139444559ee127c8665"
ROWS = (*range(26, 32), *range(34, 40))
# Napier et al. 2020, doi:10.1038/s41467-020-18961-0, CC BY 4.0.
# Source Data, Supp. Fig. 1 B:I then L:S. Rounded to six decimal places.
DATA = """
201.17 268.23 546.8 556.65 597.7 804.9 942 1076.5 122.2 284.25 258.7 679.25 701.4 593.4 724 1129.5
35.7325 456 366.95 687.45 700.15 728.1 951.7 1033.45 443.4 65.645 678.15 669.55 580.05 721.5 1131 1150.5
93.13 216.35 431.65 594 613.2 527.25 986.6 908.45 2.4365 548.85 517.75 776.65 736.25 636.25 838.45 800.35
-63.74 454.1 413.2 426.6 665.8 910.7 742.7 1033 93.13 216.35 431.65 594 613.2 527.25 986.6 908.45
66.62 485.7 371.1 737.5 748.3 863 1143 1311 -56.75 460.5 424.35 435.95 654.05 925.05 785.35 1056
111.549417 336.340833 437.958333 637.858333 665.475 707.45 927.15 1053.883333 64.88 442.45 317.15 671.75 707.9 841.25 1097.5 1278.5
169.1 308.69 179.12 423.6 420.6 656.05 808.45 756.95 311.1 184.45 250.35 147.65 454.8 406.05 694.75 761.6
133.98 186.2 494.95 746.4 768.45 957.85 897.05 1146.5 181.05 69.19 51.695 505.75 604.45 743.8 996.5 1058
502.15 660.45 489.4 525.25 564.35 729.2 893.9 788.35 193.6 126.7 387.95 530.8 638.3 851.6 713.55 1034.85
168 633.1 376.4 499.7 431.7 822.2 832 686.3 502.15 660.45 489.4 525.25 564.35 729.2 893.9 788.35
104.9 221.4 423.7 696.5 690.8 819.9 821.2 1137 161.6 606.55 349.75 459.15 370.4 733.1 765.95 599.6
239.88 312.223333 332.540833 492.558333 566.608333 725.825 827.808333 896.566667 89.78 226 466.1 786.75 767.35 891.2 902.2 1137
"""


def require(condition):
    if not condition:
        raise ValueError("Unexpected Napier workbook or ERG check result")


def cached_values(book):
    # Read only cached numbers from the pinned file. Never refresh links.
    require(sha256(book.read_bytes()).hexdigest() == SHA)
    with ZipFile(book) as z:
        sheets = ET.fromstring(z.read("xl/workbook.xml")).findall(".//{*}sheet")
        require(sheets[7].get("name") == "Supp. Fig. 1")
        nodes = ET.fromstring(z.read("xl/worksheets/sheet8.xml"))
        cells = {c.get("r"): c for c in nodes.findall(".//{*}c")}
        values = []
        for r in ROWS:
            row = [cells[c + str(r)] for c in "BCDEFGHILMNOPQRS"]
            require(all("[1]" in c.findtext("{*}f", "") for c in row[:8]))
            require(all(c.find("{*}f") is None for c in row[8:]))
            values.append([float(c.findtext("{*}v")) for c in row])
    return values


def check(data, tolerance):
    require(len(data) == 12 and all(len(row) == 16 for row in data))
    for i, label, expected in ((0, "WT", 1069.38), (6, "Nod2KO", 901.94)):
        a = [row[:8] for row in data[i:i+6]]
        b = [row[8:] for row in data[i:i+6]]
        require(a[2] == b[3])
        residual = max(abs(fsum(col)/6 - v) for col, v in zip(zip(*b), a[5]))
        require(residual < tolerance)
        endpoint = fsum(row[-1] for row in a)/6
        require(round(endpoint, 2) == expected and min(row[-1] for row in a) > 500)
        print(label, "A3 = B4, A6 vs B mean max discrepancy", residual,
              "last A mean", round(endpoint, 2))


def main():
    parser = ArgumentParser()
    parser.add_argument("--book", type=Path)
    args = parser.parse_args()
    rows = [list(map(float, row.split())) for row in DATA.strip().splitlines()]
    check(rows, 1e-6)
    if args.book is not None:
        exact = cached_values(args.book)
        require(rows == [[round(v, 6) for v in row] for row in exact])
        check(exact, 1e-10)
    print("PASS checks reproduced. Exclude these blocks from paired electrical analysis.")


if __name__ == "__main__":
    main()
